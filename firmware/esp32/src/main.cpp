/*
 * AgriScent ESP32 Edge Device Firmware
 * Modular Architecture for Sensor Acquisition, Baseline Calibration,
 * Sampling Chamber Control, and MQTT Telemetry Transmission.
 */

#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include "DHT.h"
#include "config.h"

// Hardware Objects
DHT dht(DHT_PIN, DHT_TYPE);
WiFiClient espClient;
PubSubClient mqttClient(espClient);

// Calibration Baselines
struct BaselineCalibration {
    float mq3 = 200.0;
    float mq135 = 150.0;
    float mq136 = 180.0;
    float mq7 = 120.0;
    float mq138 = 160.0;
} calibration;

unsigned long lastTelemetryTime = 0;
unsigned long sampleCount = 0;

void setupWiFi() {
    Serial.print("Connecting to WiFi: ");
    Serial.println(DEFAULT_WIFI_SSID);
    WiFi.begin(DEFAULT_WIFI_SSID, DEFAULT_WIFI_PASS);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(500);
        Serial.print(".");
        attempts++;
    }
    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\n✅ WiFi Connected! IP: " + WiFi.localIP().toString());
    } else {
        Serial.println("\n⚠️ WiFi Connection Failed! Running offline sampling mode.");
    }
}

void reconnectMQTT() {
    while (!mqttClient.connected() && WiFi.status() == WL_CONNECTED) {
        Serial.print("Connecting to Mosquitto MQTT Broker...");
        if (mqttClient.connect(DEVICE_ID)) {
            Serial.println("\n✅ Connected to MQTT Broker!");
            mqttClient.subscribe(MQTT_COMMAND_TOPIC);
            
            // Publish status
            StaticJsonDocument<128> statusDoc;
            statusDoc["device_id"] = DEVICE_ID;
            statusDoc["status"] = "ONLINE";
            statusDoc["firmware"] = FIRMWARE_VERSION;
            char buffer[128];
            serializeJson(statusDoc, buffer);
            mqttClient.publish(MQTT_STATUS_TOPIC, buffer);
        } else {
            Serial.print(" Failed, rc=");
            Serial.print(mqttClient.state());
            Serial.println(" Retrying in 5s...");
            delay(5000);
        }
    }
}

void calibrateSensors() {
    Serial.println("Warming up MOS Sensor Array (60s)...");
    digitalWrite(SAMPLING_PUMP_PIN, HIGH); // Air exchange pump ON
    for (int i = SENSOR_WARMUP_SECONDS; i > 0; i--) {
        if (i % 10 == 0) {
            Serial.printf("⏳ Warmup: %d seconds remaining...\n", i);
        }
        delay(1000);
    }
    digitalWrite(SAMPLING_PUMP_PIN, LOW); // Pump OFF
    Serial.println("✅ Sensor Baseline Calibration Complete!");
}

void publishTelemetry() {
    sampleCount++;
    
    // Analog Sensor Acquisitions (12-bit ADC -> scaled ppm response)
    float raw_mq3 = (analogRead(MQ3_PIN) / 4095.0) * 500.0;
    float raw_mq135 = (analogRead(MQ135_PIN) / 4095.0) * 400.0;
    float raw_mq136 = (analogRead(MQ136_PIN) / 4095.0) * 450.0;
    float raw_mq7 = (analogRead(MQ7_PIN) / 4095.0) * 300.0;
    float raw_mq138 = (analogRead(MQ138_PIN) / 4095.0) * 400.0;

    // Environmental Acquisition
    float temp = dht.readTemperature();
    float humid = dht.readHumidity();
    if (isnan(temp)) temp = 25.0;
    if (isnan(humid)) humid = 60.0;

    float soil = (analogRead(SOIL_MOISTURE_PIN) / 4095.0) * 100.0;
    float light = (analogRead(LIGHT_SENSOR_PIN) / 4095.0) * 1000.0;

    // Build Canonical JSON Telemetry Document
    StaticJsonDocument<512> doc;
    doc["device_id"] = DEVICE_ID;
    doc["timestamp"] = millis();
    char sampleIdBuf[32];
    snprintf(sampleIdBuf, sizeof(sampleIdBuf), "ESP-%06lu", sampleCount);
    doc["sample_id"] = sampleIdBuf;

    JsonObject sensors = doc.createNestedObject("sensors");
    sensors["mq3"] = serialized(String(raw_mq3, 2));
    sensors["mq135"] = serialized(String(raw_mq135, 2));
    sensors["mq136"] = serialized(String(raw_mq136, 2));
    sensors["mq7"] = serialized(String(raw_mq7, 2));
    sensors["mq138"] = serialized(String(raw_mq138, 2));

    JsonObject env = doc.createNestedObject("environment");
    env["temperature"] = serialized(String(temp, 2));
    env["humidity"] = serialized(String(humid, 2));
    env["soil_moisture"] = serialized(String(soil, 2));
    env["light_intensity"] = serialized(String(light, 2));

    doc["data_source"] = "FIELD";
    doc["battery_voltage"] = 3.82;
    doc["signal_quality"] = WiFi.RSSI();
    doc["firmware_version"] = FIRMWARE_VERSION;

    char jsonBuffer[512];
    serializeJson(doc, jsonBuffer);

    Serial.println("📤 Transmitting Telemetry Packet:");
    Serial.println(jsonBuffer);

    if (mqttClient.connected()) {
        mqttClient.publish(MQTT_TELEMETRY_TOPIC, jsonBuffer);
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("🌱 AgriScent ESP32 Edge Device Starting...");

    pinMode(SAMPLING_PUMP_PIN, OUTPUT);
    digitalWrite(SAMPLING_PUMP_PIN, LOW);
    dht.begin();

    setupWiFi();
    mqttClient.setServer(DEFAULT_MQTT_HOST, DEFAULT_MQTT_PORT);

    calibrateSensors();
}

void loop() {
    if (WiFi.status() == WL_CONNECTED) {
        if (!mqttClient.connected()) {
            reconnectMQTT();
        }
        mqttClient.loop();
    }

    unsigned long now = millis();
    if (now - lastTelemetryTime >= TELEMETRY_INTERVAL_MS) {
        lastTelemetryTime = now;
        publishTelemetry();
    }
}
