# Sensor Calibration & Baseline Drift Correction Protocol

## MOS Sensor Warmup & Baseline Protocol

1. **Thermal Equilibrium**: Metal Oxide Semiconductor (MOS) sensors require an internal heater element to operate (~200°C - 400°C). The ESP32 firmware executes a mandatory 60-second pre-sampling warmup sequence before recording baseline readings.
2. **Clean Air Reference Baseline ($R_0$)**:
   - Clean air zero-level readings are captured in ambient, unpolluted environment.
   - Default Baselines:
     - MQ-3: 200.0 ppm
     - MQ-135: 150.0 ppm
     - MQ-136: 180.0 ppm
     - MQ-7: 120.0 ppm
     - MQ-138: 160.0 ppm

3. **Relative Response Scaling ($\Delta R / R_0$)**:
   To eliminate long-term sensor degradation drift, the backend computes relative VOC response:
   $$\text{Response} = \frac{R_s - R_0}{R_0}$$
