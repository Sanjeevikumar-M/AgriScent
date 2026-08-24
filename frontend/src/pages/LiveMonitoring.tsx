import React from 'react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from 'recharts';
import { TelemetryPacket } from '../types';

interface LiveMonitoringProps {
  history: TelemetryPacket[];
}

export const LiveMonitoring: React.FC<LiveMonitoringProps> = ({ history }) => {
  const chartData = history.map((pkt, idx) => ({
    time: pkt.timestamp ? new Date(pkt.timestamp).toLocaleTimeString() : `T-${history.length - idx}`,
    MQ3: pkt.sensors?.mq3 || 0,
    MQ135: pkt.sensors?.mq135 || 0,
    MQ136: pkt.sensors?.mq136 || 0,
    MQ7: pkt.sensors?.mq7 || 0,
    MQ138: pkt.sensors?.mq138 || 0,
    Temp: pkt.environment?.temperature || 0,
    Humid: pkt.environment?.humidity || 0,
    Soil: pkt.environment?.soil_moisture || 0,
  }));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Real-Time VOC Sensor Array Telemetry</h2>
          <p className="text-xs text-slate-400">Live WebSockets stream from MOS sensor array (MQ-3, MQ-135, MQ-136, MQ-7, MQ-138)</p>
        </div>
        <span className="text-xs px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-400 font-mono border border-emerald-500/30">
          Buffer Size: {history.length} samples
        </span>
      </div>

      {/* VOC Sensors Chart */}
      <div className="glass-card p-6 rounded-2xl border border-slate-800">
        <h3 className="text-sm font-semibold text-slate-300 mb-4">VOC Sensors Concentration (PPM)</h3>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
              <Legend />
              <Line type="monotone" dataKey="MQ3" stroke="#ef4444" strokeWidth={2} dot={false} name="MQ-3 (Alcohol/VOC)" />
              <Line type="monotone" dataKey="MQ135" stroke="#3b82f6" strokeWidth={2} dot={false} name="MQ-135 (Air Quality)" />
              <Line type="monotone" dataKey="MQ136" stroke="#a855f7" strokeWidth={2} dot={false} name="MQ-136 (H2S)" />
              <Line type="monotone" dataKey="MQ7" stroke="#f59e0b" strokeWidth={2} dot={false} name="MQ-7 (CO)" />
              <Line type="monotone" dataKey="MQ138" stroke="#10b981" strokeWidth={2} dot={false} name="MQ-138 (Ethanol)" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Environmental Telemetry Chart */}
      <div className="glass-card p-6 rounded-2xl border border-slate-800">
        <h3 className="text-sm font-semibold text-slate-300 mb-4">Environmental Context Dynamics</h3>
        <div className="h-60 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
              <Legend />
              <Line type="monotone" dataKey="Temp" stroke="#f87171" strokeWidth={2} dot={false} name="Temp (°C)" />
              <Line type="monotone" dataKey="Humid" stroke="#38bdf8" strokeWidth={2} dot={false} name="Humidity (%)" />
              <Line type="monotone" dataKey="Soil" stroke="#4ade80" strokeWidth={2} dot={false} name="Soil Moisture (%)" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
