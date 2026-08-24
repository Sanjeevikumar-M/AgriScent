# AgriScent MQTT Topic Architecture & Messaging Protocols

## Topic Structure

| Topic Pattern | Direction | Purpose | Payload Schema |
| :--- | :--- | :--- | :--- |
| `agriscent/device/{device_id}/telemetry` | ESP32 -> Backend | Raw sensor array & environmental telemetry | `SensorReadingCreate` |
| `agriscent/device/{device_id}/status` | ESP32 -> Backend | Device online/offline heartbeat | `{"status": "ONLINE"}` |
| `agriscent/device/{device_id}/command` | Backend -> ESP32 | Remote sampling pump / calibration control | `{"command": "CALIBRATE"}` |
| `agriscent/prediction/{device_id}` | Backend -> MQTT | AI prediction event publication | `PredictionResponse` |
| `agriscent/alert/{device_id}` | Backend -> MQTT | High risk alert event publication | `AlertResponse` |
