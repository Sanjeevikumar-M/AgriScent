/*
 * AgriScent ESP32 - Plant Stress Detection System
 * Hardware: ESP32 + MOS Sensor Array + Environmental Sensors
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include "DHT.h"

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT settings
const char* mqtt_server = "broker.hivemq.com";  // Free MQTT broker
const int mqtt_port = 1883;
const char* mqtt_topic = "agriscent/sensor_data";
const char* mqtt_alert_topic = "agriscent/alerts";

// Pin definitions
#define MQ3_PIN A0      // Alcohol/VOC sensor
#define MQ135_PIN A3    // Air quality/CO2 sensor  
#define MQ136_PIN A6    // H2S sensor
#define MQ7_PIN A7      // CO sensor
#define MQ138_PIN A4    // Ethanol sensor

#define DHT_PIN 4       // Temperature & Humidity
#define DHT_TYPE DHT22

#define SOIL_MOISTURE_PIN A1
#define LIGHT_SENSOR_PIN A2
#define PUMP_PIN 5      // Air sampling pump

// Sensor objects
DHT dht(DHT_PIN, DHT_TYPE);
WiFiClient espClient;
PubSubClient client(espClient);

// Global variables
unsigned long lastSensorReading = 0;
const unsigned long SENSOR_INTERVAL = 30000; // 30 seconds

// Calibration values (adjust based on your sensors)
struct SensorCalibration {
  float mq3_baseline = 200.0;
  float mq135_baseline = 150.0;
  float mq136_baseline = 180.0;
  float mq7_baseline = 120.0;
  float mq138_baseline = 160.0;
} cal;

// Sensor readings structure
struct SensorData {
  float mq3;
  float mq135;
  float mq136; 
  float mq7;
  float mq138;
  float temperature;
  float humidity;
  float soil_moisture;
  float light_intensity;
  String timestamp;
} sensorData;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("🌱 AgriScent System Starting...");
  
  // Initialize sensors
  dht.begin();
  pinMode(PUMP_PIN, OUTPUT);
  digitalWrite(PUMP_PIN, LOW);
  
  // Initialize WiFi
  setupWiFi();
  
  // Initialize MQTT
  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(mqttCallback);
  
  // Warm up MOS sensors
  Serial.println("Warming up MOS sensors (60s)...");
  for(int i = 60; i > 0; i--) {
    Serial.print("⏳ ");
    Serial.print(i);
    Serial.println("s remaining");
    delay(1000);
  }
  
  Serial.println("✅ System Ready!");
}

void loop() {
  // Maintain MQTT connection
  if (!client.connected()) {
    reconnectMQTT();
  }
  client.loop();
  
  // Read sensors at intervals
  unsigned long now = millis();
  if (now - lastSensorReading > SENSOR_INTERVAL) {
    lastSensorReading = now;
    
    // Read all sensors
    readSensors();
    
    // Display readings
    displayReadings();
    
    // Send to cloud via MQTT
    sendMQTTData();
    
    // Simple local classification
    String condition = classifyCondition();
    Serial.println("🤖 Predicted Condition: " + condition);
    
    // Send alert if needed
    if (condition != "healthy") {
      sendAlert(condition);
    }
  }
  
  delay(1000);
}

void setupWiFi() {
  delay(10);
  Serial.println();
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("✅ WiFi Connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("❌ WiFi Connection Failed!");
  }
}

void reconnectMQTT() {
  while (!client.connected()) {
    Serial.print("Connecting to MQTT...");
    
    String clientId = "AgriScent-";
    clientId += String(random(0xffff), HEX);
    
    if (client.connect(clientId.c_str())) {
      Serial.println(" ✅ Connected!");
    } else {
      Serial.print(" ❌ Failed, rc=");
      Serial.print(client.state());
      Serial.println(" Retrying in 5 seconds");
      delay(5000);
    }
  }
}

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  Serial.print("📩 MQTT Message received [");
  Serial.print(topic);
  Serial.print("]: ");
  
  for (int i = 0; i < length; i++) {
    Serial.print((char)payload[i]);
  }
  Serial.println();
}

void readSensors() {
  Serial.println("📊 Reading sensors...");
  
  // Turn on sampling pump
  digitalWrite(PUMP_PIN, HIGH);
  delay(5000); // 5 second sampling
  
  // Read VOC sensors (multiple readings for stability)
  sensorData.mq3 = readMQSensor(MQ3_PIN, 10);
  sensorData.mq135 = readMQSensor(MQ135_PIN, 10);
  sensorData.mq136 = readMQSensor(MQ136_PIN, 10);
  sensorData.mq7 = readMQSensor(MQ7_PIN, 10);
  sensorData.mq138 = readMQSensor(MQ138_PIN, 10);
  
  // Turn off pump
  digitalWrite(PUMP_PIN, LOW);
  
  // Read environmental sensors
  sensorData.temperature = dht.readTemperature();
  sensorData.humidity = dht.readHumidity();
  
  // Read analog sensors
  sensorData.soil_moisture = (analogRead(SOIL_MOISTURE_PIN) / 4095.0) * 100;
  sensorData.light_intensity = (analogRead(LIGHT_SENSOR_PIN) / 4095.0) * 1000;
  
  // Create timestamp
  sensorData.timestamp = String(millis());
  
  // Handle sensor errors
  if (isnan(sensorData.temperature)) sensorData.temperature = -999;
  if (isnan(sensorData.humidity)) sensorData.humidity = -999;
}

float readMQSensor(int pin, int samples) {
  float sum = 0;
  for(int i = 0; i < samples; i++) {
    sum += analogRead(pin);
    delay(10);
  }
  
  float average = sum / samples;
  // Convert to voltage then to ppm (simplified)
  float voltage = (average / 4095.0) * 3.3;
  float ppm = voltage * 100; // Simplified conversion
  
  return ppm;
}

void displayReadings() {
  Serial.println("\n📈 Current Sensor Readings:");
  Serial.println("VOC Sensors:");
  Serial.printf("  MQ-3 (Alcohol): %.1f ppm\n", sensorData.mq3);
  Serial.printf("  MQ-135 (Air Quality): %.1f ppm\n", sensorData.mq135);
  Serial.printf("  MQ-136 (H2S): %.1f ppm\n", sensorData.mq136);
  Serial.printf("  MQ-7 (CO): %.1f ppm\n", sensorData.mq7);
  Serial.printf("  MQ-138 (Ethanol): %.1f ppm\n", sensorData.mq138);
  
  Serial.println("Environmental:");
  Serial.printf("  Temperature: %.1f°C\n", sensorData.temperature);
  Serial.printf("  Humidity: %.1f%%\n", sensorData.humidity);
  Serial.printf("  Soil Moisture: %.1f%%\n", sensorData.soil_moisture);
  Serial.printf("  Light: %.1f lux\n", sensorData.light_intensity);
}

void sendMQTTData() {
  if (!client.connected()) return;
  
  // Create JSON payload
  DynamicJsonDocument doc(1024);
  
  doc["timestamp"] = sensorData.timestamp;
  doc["device_id"] = WiFi.macAddress();
  
  // VOC sensors
  JsonObject voc = doc.createNestedObject("voc_sensors");
  voc["MQ3"] = sensorData.mq3;
  voc["MQ135"] = sensorData.mq135;
  voc["MQ136"] = sensorData.mq136;
  voc["MQ7"] = sensorData.mq7;
  voc["MQ138"] = sensorData.mq138;
  
  // Environmental sensors
  JsonObject env = doc.createNestedObject("environmental");
  env["temperature"] = sensorData.temperature;
  env["humidity"] = sensorData.humidity;
  env["soil_moisture"] = sensorData.soil_moisture;
  env["light_intensity"] = sensorData.light_intensity;
  
  // Serialize and send
  String payload;
  serializeJson(doc, payload);
  
  if (client.publish(mqtt_topic, payload.c_str())) {
    Serial.println("📤 Data sent to MQTT successfully");
  } else {
    Serial.println("❌ MQTT publish failed");
  }
}

String classifyCondition() {
  // Simple rule-based classification (replace with ML model)
  
  // Check for disease indicators
  if (sensorData.mq3 > cal.mq3_baseline + 50 && 
      sensorData.mq138 > cal.mq138_baseline + 40) {
    return "disease";
  }
  
  // Check for pest activity
  if (sensorData.mq136 > cal.mq136_baseline + 30 && 
      sensorData.mq7 > cal.mq7_baseline + 25) {
    return "pest";
  }
  
  // Check for water stress
  if (sensorData.soil_moisture < 20 && 
      sensorData.mq135 > cal.mq135_baseline + 20) {
    return "drought_stress";
  }
  
  // Check for ripening
  if (sensorData.mq7 > cal.mq7_baseline + 60 && 
      sensorData.mq3 > cal.mq3_baseline + 30) {
    return "ripening";
  }
  
  return "healthy";
}

void sendAlert(String condition) {
  if (!client.connected()) return;
  
  DynamicJsonDocument alertDoc(512);
  
  alertDoc["timestamp"] = sensorData.timestamp;
  alertDoc["device_id"] = WiFi.macAddress();
  alertDoc["alert_level"] = getAlertLevel(condition);
  alertDoc["condition"] = condition;
  alertDoc["message"] = getAlertMessage(condition);
  alertDoc["action"] = getRecommendedAction(condition);
  
  String alertPayload;
  serializeJson(alertDoc, alertPayload);
  
  if (client.publish(mqtt_alert_topic, alertPayload.c_str())) {
    Serial.println("🚨 Alert sent: " + condition);
  }
}

String getAlertLevel(String condition) {
  if (condition == "disease" || condition == "pest") return "HIGH";
  if (condition == "drought_stress") return "MEDIUM";
  return "LOW";
}

String getAlertMessage(String condition) {
  if (condition == "disease") return "🚨 DISEASE DETECTED!";
  if (condition == "pest") return "🐛 PEST ACTIVITY DETECTED!";
  if (condition == "drought_stress") return "💧 WATER STRESS DETECTED!";
  if (condition == "ripening") return "🍎 RIPENING DETECTED!";
  return "ℹ️ Normal condition";
}

String getRecommendedAction(String condition) {
  if (condition == "disease") return "Scout field immediately, consider fungicide";
  if (condition == "pest") return "Check for pest damage, apply pesticide";
  if (condition == "drought_stress") return "Increase irrigation frequency";
  if (condition == "ripening") return "Plan harvest timing";
  return "Continue monitoring";
}

// Calibration function (run once during setup)
void calibrateSensors() {
  Serial.println("🔧 Calibrating sensors in clean air...");
  
  digitalWrite(PUMP_PIN, HIGH);
  delay(5000);
  
  float mq3_sum = 0, mq135_sum = 0, mq136_sum = 0, mq7_sum = 0, mq138_sum = 0;
  int samples = 20;
  
  for(int i = 0; i < samples; i++) {
    mq3_sum += readMQSensor(MQ3_PIN, 5);
    mq135_sum += readMQSensor(MQ135_PIN, 5);
    mq136_sum += readMQSensor(MQ136_PIN, 5);
    mq7_sum += readMQSensor(MQ7_PIN, 5);
    mq138_sum += readMQSensor(MQ138_PIN, 5);
    
    Serial.print(".");
    delay(1000);
  }
  
  cal.mq3_baseline = mq3_sum / samples;
  cal.mq135_baseline = mq135_sum / samples;
  cal.mq136_baseline = mq136_sum / samples;
  cal.mq7_baseline = mq7_sum / samples;
  cal.mq138_baseline = mq138_sum / samples;
  
  digitalWrite(PUMP_PIN, LOW);
  
  Serial.println("\n✅ Calibration complete!");
  Serial.printf("Baselines - MQ3: %.1f, MQ135: %.1f, MQ136: %.1f, MQ7: %.1f, MQ138: %.1f\n",
                cal.mq3_baseline, cal.mq135_baseline, cal.mq136_baseline, 
                cal.mq7_baseline, cal.mq138_baseline);
}