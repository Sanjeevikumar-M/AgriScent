# AgriScent — Symposium Presentation & Defense Guide

## Project Pitch & Problem Statement

**Problem**: Early plant stress (fungal disease, pest infestation, drought) causes up to 40% agricultural yield loss worldwide. Traditional visual inspection identifies disease only *after* visible leaf lesions emerge, when tissue damage is irreversible.

**Novel Solution**: Plants emit volatile organic compounds (VOCs) within hours of pathogen attack or stress. **AgriScent** captures these invisible botanical VOC emission patterns using an electronic-nose (e-nose) array, extracts high-dimensional cross-sensor signatures, applies machine learning to identify specific stress conditions, and alerts farmers pre-symptomatically.

---

## Technical Highlights to Emphasize to Judges

1. **Separation of Concerns**:
   - ESP32 handles low-level analog sampling, baseline thermal warmup, and MQTT transmission.
   - Heavy feature extraction, baseline drift correction, ML inference, and risk confirmation are centralized in the FastAPI backend service.

2. **Explainable AI (XAI)**:
   - Predictions are accompanied by Random Forest feature attribution bars showing which specific VOC sensor (e.g., MQ-3 ethanol vs MQ-136 H2S) drove the model's classification.

3. **Temporal Confirmation Risk Engine**:
   - Prevents false alarms by requiring N consecutive high-confidence stress windows before triggering high-risk alerts.

4. **Scientific Integrity**:
   - Clear tagging of data sources into `SIMULATED`, `LABORATORY`, and `FIELD` tiers.

---

## Anticipated Symposium Questions & Standard Responses

### Q1: "How do metal oxide sensors (MOS) distinguish specific VOC gases if they have overlapping sensitivity?"
> **Response**: Individual MOS sensors are non-specific. AgriScent resolves this by treating the 5-sensor array output as a multi-dimensional pattern (e-nose fingerprint). Cross-sensor ratios (e.g., MQ-3/MQ-138) and relative response amplitudes allow machine learning models (Random Forest) to differentiate pathogen fungal stress from pest wounding and drought.

### Q2: "How do you handle environmental temperature and humidity interference?"
> **Response**: MOS sensor resistance fluctuates with ambient temperature and humidity. The AgriScent backend applies an empirical compensation model relative to reference calibration (25°C, 50% RH) and calculates baseline-normalized relative responses ($\Delta R / R_0$).

### Q3: "Is your accuracy tested on real field plants or synthetic data?"
> **Response**: We maintain complete scientific transparency. Our current symposium demonstration benchmark is evaluated on controlled time-series dataset splits. The system architecture is built with an explicit data-tier pipeline (`SIMULATED`, `LABORATORY`, `FIELD`) to seamlessly ingest lab chamber trials as physical hardware validation progresses.
