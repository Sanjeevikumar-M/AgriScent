#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>

// Device Metadata
#define DEVICE_ID "AGRI-ESP32-001"
#define FIRMWARE_VERSION "v1.2.0"

// Network Credentials (Override via .env or serial setup)
#define DEFAULT_WIFI_SSID "AgriScent_Network"
#define DEFAULT_WIFI_PASS "AgriScent2026!"

// MQTT Settings
#define DEFAULT_MQTT_HOST "192.168.1.100"
#define DEFAULT_MQTT_PORT 1883
#define MQTT_TELEMETRY_TOPIC "agriscent/device/AGRI-ESP32-001/telemetry"
#define MQTT_STATUS_TOPIC    "agriscent/device/AGRI-ESP32-001/status"
#define MQTT_COMMAND_TOPIC   "agriscent/device/AGRI-ESP32-001/command"

// Pin Definitions
#define MQ3_PIN 36     // VP (ADC1_0)
#define MQ135_PIN 39   // VN (ADC1_3)
#define MQ136_PIN 34   // ADC1_6
#define MQ7_PIN 35     // ADC1_7
#define MQ138_PIN 32   // ADC1_4

#define DHT_PIN 4      // Temperature & Humidity
#define DHT_TYPE DHT22

#define SOIL_MOISTURE_PIN 33
#define LIGHT_SENSOR_PIN 25
#define SAMPLING_PUMP_PIN 5

// Telemetry & Warmup Timing
#define SENSOR_WARMUP_SECONDS 60
#define TELEMETRY_INTERVAL_MS 15000

#endif
