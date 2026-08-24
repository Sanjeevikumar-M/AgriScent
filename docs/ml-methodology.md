# Machine Learning Pipeline & Feature Methodology

## Feature Pipeline & Feature Engineering

For each telemetry sample, AgriScent extracts 24 statistical, dynamic, cross-sensor ratio, and composite stress features:

1. **Raw Signals**: `mq3`, `mq135`, `mq136`, `mq7`, `mq138`
2. **Environmental Context**: `temperature`, `humidity`, `soil_moisture`, `light_intensity`
3. **Statistical Array Aggregation**: `voc_total`, `voc_mean`, `voc_std`, `voc_max`, `voc_min`, `voc_range`
4. **Cross-Sensor Fingerprint Ratios**:
   - `ratio_mq3_mq138` = MQ3 / MQ138 (Ethanol/Alcohol balance)
   - `ratio_mq135_mq3` = MQ135 / MQ3 (CO2/Alcohol balance)
   - `ratio_mq136_mq135` = MQ136 / MQ135 (H2S/CO2 ratio)
   - `ratio_mq7_mq136` = MQ7 / MQ136 (Esters/H2S balance)
5. **Composite Indices**:
   - `disease_voc_index` = (MQ3 + MQ138 * 1.2) / 2.0
   - `pest_voc_index` = (MQ136 * 1.1 + MQ7) / 2.0
   - `drought_risk_index` = (MQ135 / SoilMoisture) * (Temperature / 25.0)

## Model Benchmarking & Selection

The `ml.src.train` pipeline benchmarks 3 algorithms:
- **Random Forest Classifier** (Selected Production Model: High accuracy, native feature attributions)
- **Logistic Regression** (Linear baseline)
- **Support Vector Machine (SVC)** (Kernel space classifier)

## Preventing Data Leakage

Train/test splits are stratified by plant condition. When session grouping is available, trial sessions/plants are grouped intact to ensure consecutive correlated time-series measurements never bleed across train and validation sets.
