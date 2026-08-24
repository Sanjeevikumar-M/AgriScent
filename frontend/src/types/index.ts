export type DataSourceType = 'SIMULATED' | 'LABORATORY' | 'FIELD';
export type PlantConditionType = 'healthy' | 'disease' | 'pest' | 'drought_stress' | 'ripening';
export type RiskLevelType = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type AlertSeverityType = 'INFO' | 'WARNING' | 'HIGH' | 'CRITICAL';

export interface VOCSensors {
  mq3: number;
  mq135: number;
  mq136: number;
  mq7: number;
  mq138: number;
}

export interface EnvironmentData {
  temperature: number;
  humidity: number;
  soil_moisture: number;
  light_intensity: number;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
  value?: number;
}

export interface PredictionData {
  condition: PlantConditionType;
  confidence: number;
  risk_level: RiskLevelType;
  model_version: string;
  probabilities: Record<string, number>;
  top_features: FeatureImportance[];
}

export interface AlertData {
  id: number;
  device_id: string;
  alert_type: string;
  severity: AlertSeverityType;
  title: string;
  message: string;
  status: 'OPEN' | 'ACKNOWLEDGED' | 'RESOLVED';
  created_at: string;
}

export interface TelemetryPacket {
  type: string;
  device_id: string;
  timestamp: string;
  sensors: VOCSensors;
  environment: EnvironmentData;
  prediction: PredictionData;
  alert?: AlertData;
  data_source: DataSourceType;
}

export interface DeviceItem {
  id: number;
  device_id: string;
  name: string;
  crop: string;
  location: string;
  status: 'ONLINE' | 'OFFLINE' | 'MAINTENANCE';
  firmware_version: string;
  last_seen: string;
}

export interface ExperimentItem {
  id: number;
  experiment_id: string;
  title: string;
  crop: string;
  plant_id: string;
  treatment: string;
  data_source: DataSourceType;
  status: string;
  start_time: string;
}
