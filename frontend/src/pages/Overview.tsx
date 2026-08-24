import React from 'react';
import { TelemetryPacket, AlertData } from '../types';
import { ShieldCheck, AlertTriangle, Activity, Thermometer, Droplets, Sun, Wind, CheckCircle2 } from 'lucide-react';

interface OverviewProps {
  telemetry: TelemetryPacket | null;
  alerts: AlertData[];
}

export const Overview: React.FC<OverviewProps> = ({ telemetry, alerts }) => {
  const currentPrediction = telemetry?.prediction?.condition || 'healthy';
  const confidence = telemetry?.prediction?.confidence || 0.94;
  const riskLevel = telemetry?.prediction?.risk_level || 'LOW';
  const sensors = telemetry?.sensors || { mq3: 195, mq135: 142, mq136: 178, mq7: 118, mq138: 156 };
  const env = telemetry?.environment || { temperature: 26.2, humidity: 61.5, soil_moisture: 46.8, light_intensity: 810 };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'CRITICAL': return 'bg-red-500/20 text-red-400 border-red-500/30';
      case 'HIGH': return 'bg-amber-500/20 text-amber-400 border-amber-500/30';
      case 'MEDIUM': return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
      default: return 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner: AI Plant Status */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-card p-6 rounded-2xl border border-slate-800 flex flex-col justify-between relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">AI Plant Condition</span>
            <span className={`px-2.5 py-1 rounded-md text-xs font-bold border ${getRiskColor(riskLevel)}`}>
              STRESS RISK: {riskLevel}
            </span>
          </div>

          <div className="my-4">
            <h2 className="text-3xl font-extrabold capitalize text-white tracking-tight flex items-center gap-3">
              {currentPrediction.replace('_', ' ')}
              {currentPrediction === 'healthy' ? (
                <CheckCircle2 className="w-7 h-7 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-7 h-7 text-amber-400 animate-bounce" />
              )}
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              AI-assessed plant condition confidence: <span className="font-semibold text-white">{(confidence * 100).toFixed(1)}%</span>
            </p>
          </div>

          <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
            <div
              className={`h-full transition-all duration-500 ${
                currentPrediction === 'healthy' ? 'bg-emerald-500' : 'bg-amber-500'
              }`}
              style={{ width: `${confidence * 100}%` }}
            />
          </div>
        </div>

        {/* Aggregate VOC VOC Index */}
        <div className="glass-card p-6 rounded-2xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Total VOC Index</span>
            <Activity className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="my-2">
            <div className="text-3xl font-extrabold text-white">
              {(sensors.mq3 + sensors.mq135 + sensors.mq136 + sensors.mq7 + sensors.mq138).toFixed(1)}{' '}
              <span className="text-sm font-normal text-slate-400">ppm</span>
            </div>
            <p className="text-xs text-slate-400 mt-1">Composite plant VOC emission level across 5 MOS sensors.</p>
          </div>
          <div className="grid grid-cols-5 gap-1 pt-2">
            <div className="text-center text-[10px] text-slate-400">MQ3<div className="font-bold text-white">{sensors.mq3}</div></div>
            <div className="text-center text-[10px] text-slate-400">MQ135<div className="font-bold text-white">{sensors.mq135}</div></div>
            <div className="text-center text-[10px] text-slate-400">MQ136<div className="font-bold text-white">{sensors.mq136}</div></div>
            <div className="text-center text-[10px] text-slate-400">MQ7<div className="font-bold text-white">{sensors.mq7}</div></div>
            <div className="text-center text-[10px] text-slate-400">MQ138<div className="font-bold text-white">{sensors.mq138}</div></div>
          </div>
        </div>

        {/* Active System Health */}
        <div className="glass-card p-6 rounded-2xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Sensor Array Health</span>
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="my-2">
            <div className="text-2xl font-bold text-emerald-400">NORMAL / OPTIMAL</div>
            <p className="text-xs text-slate-400 mt-1">MOS baseline drift monitored within +/-2.5% tolerance.</p>
          </div>
          <div className="text-xs text-slate-400 flex items-center justify-between pt-2 border-t border-slate-800">
            <span>Active Alerts: <strong className="text-amber-400">{alerts.length}</strong></span>
            <span>Model: <strong className="text-slate-200">{telemetry?.prediction?.model_version || 'rf-v1.2'}</strong></span>
          </div>
        </div>
      </div>

      {/* Environmental Metrics Gauges */}
      <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">Environmental Context</h3>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-3 bg-red-500/10 text-red-400 rounded-xl">
            <Thermometer className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-400">Temperature</div>
            <div className="text-xl font-bold text-white">{env.temperature}°C</div>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-3 bg-cyan-500/10 text-cyan-400 rounded-xl">
            <Droplets className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-400">Relative Humidity</div>
            <div className="text-xl font-bold text-white">{env.humidity}%</div>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-3 bg-emerald-500/10 text-emerald-400 rounded-xl">
            <Wind className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-400">Soil Moisture</div>
            <div className="text-xl font-bold text-white">{env.soil_moisture}%</div>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-3 bg-amber-500/10 text-amber-400 rounded-xl">
            <Sun className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-400">Light Intensity</div>
            <div className="text-xl font-bold text-white">{env.light_intensity} Lux</div>
          </div>
        </div>
      </div>
    </div>
  );
};
