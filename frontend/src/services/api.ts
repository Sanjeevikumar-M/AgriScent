import { DeviceItem, AlertData, ExperimentItem, TelemetryPacket } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE_URL}/health`);
  return res.json();
}

export async function fetchDevices(): Promise<DeviceItem[]> {
  const res = await fetch(`${API_BASE_URL}/devices`);
  return res.json();
}

export async function fetchLatestSensors(deviceId?: string): Promise<any[]> {
  const url = deviceId ? `${API_BASE_URL}/sensors/latest?device_id=${deviceId}` : `${API_BASE_URL}/sensors/latest`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchLatestPrediction(deviceId?: string) {
  const url = deviceId ? `${API_BASE_URL}/predictions/latest?device_id=${deviceId}` : `${API_BASE_URL}/predictions/latest`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchAlerts(status?: string): Promise<AlertData[]> {
  const url = status ? `${API_BASE_URL}/alerts?status=${status}` : `${API_BASE_URL}/alerts`;
  const res = await fetch(url);
  return res.json();
}

export async function acknowledgeAlert(alertId: number) {
  const res = await fetch(`${API_BASE_URL}/alerts/${alertId}/acknowledge`, {
    method: 'POST'
  });
  return res.json();
}

export async function fetchExperiments(): Promise<ExperimentItem[]> {
  const res = await fetch(`${API_BASE_URL}/experiments`);
  return res.json();
}

export async function createExperiment(payload: Partial<ExperimentItem>) {
  const res = await fetch(`${API_BASE_URL}/experiments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function fetchStatistics() {
  const res = await fetch(`${API_BASE_URL}/statistics`);
  return res.json();
}
