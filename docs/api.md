# AgriScent REST API & WebSocket Specification

## API Endpoints

### 1. System Health
- **`GET /api/v1/health`**
  - Returns backend health, MQTT broker status, and API version.

### 2. Devices
- **`GET /api/v1/devices`**
  - Returns list of registered IoT e-nose devices, crops, and last seen timestamps.
- **`POST /api/v1/devices`**
  - Registers new ESP32 edge device.

### 3. Sensors
- **`GET /api/v1/sensors/latest`**
  - Query parameters: `device_id` (optional), `limit` (default 20).
  - Returns latest sensor telemetry readings.
- **`GET /api/v1/sensors/history`**
  - Query parameters: `device_id` (required), `limit` (default 100).

### 4. Predictions & Explainability
- **`GET /api/v1/predictions/latest`**
  - Returns latest AI condition assessment, confidence score, risk level, and top feature attributions.
- **`GET /api/v1/predictions/history`**

### 5. Early Warning Alerts
- **`GET /api/v1/alerts`**
  - Query parameters: `device_id`, `status` (`OPEN`, `ACKNOWLEDGED`, `RESOLVED`).
- **`POST /api/v1/alerts/{id}/acknowledge`**

### 6. Research Experiments
- **`GET /api/v1/experiments`**
- **`POST /api/v1/experiments`**

### 7. Real-Time WebSocket Stream
- **`WS /ws/live`**
  - Continuous JSON telemetry packet broadcast on incoming MQTT readings.
