import React from 'react';
import { TelemetryPacket } from '../types';
import { Brain, Cpu, BarChart2, Layers } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from 'recharts';

interface AiAnalysisProps {
  telemetry: TelemetryPacket | null;
}

export const AiAnalysis: React.FC<AiAnalysisProps> = ({ telemetry }) => {
  const pred = telemetry?.prediction;
  const probabilities = pred?.probabilities || {
    healthy: 0.94, disease: 0.02, pest: 0.01, drought_stress: 0.02, ripening: 0.01
  };
  const topFeatures = pred?.top_features || [
    { feature: 'mq3', importance: 0.28, value: 210 },
    { feature: 'mq138', importance: 0.24, value: 175 },
    { feature: 'disease_voc_index', importance: 0.18, value: 192 }
  ];

  const probData = Object.entries(probabilities).map(([cond, val]) => ({
    condition: cond.replace('_', ' '),
    probability: Number((val * 100).toFixed(1))
  }));

  const colors = ['#10b981', '#ef4444', '#a855f7', '#f59e0b', '#3b82f6'];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Brain className="w-5 h-5 text-emerald-400" />
          AI Diagnosis & Feature Attribution (Explainable AI)
        </h2>
        <p className="text-xs text-slate-400">Random Forest model classification with top contributing sensor signals</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Model Probabilities Bar Chart */}
        <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-200">Class Probabilities Breakdown</h3>
            <span className="text-xs text-slate-400 font-mono">Model: {pred?.model_version || 'rf-v1.2'}</span>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={probData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis type="number" domain={[0, 100]} stroke="#94a3b8" fontSize={11} unit="%" />
                <YAxis dataKey="condition" type="category" stroke="#94a3b8" fontSize={11} width={100} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
                <Bar dataKey="probability" radius={[0, 4, 4, 0]}>
                  {probData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Feature Importance Attribution */}
        <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-200">Top Contributing Sensor Features</h3>
            <span className="text-xs text-emerald-400 font-semibold">Model Attribution</span>
          </div>

          <div className="space-y-3 pt-2">
            {topFeatures.map((tf, idx) => (
              <div key={idx} className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-semibold text-slate-200 font-mono">{tf.feature}</span>
                  <span className="text-emerald-400 font-bold">{(tf.importance * 100).toFixed(1)}% importance</span>
                </div>
                <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                  <div
                    className="bg-emerald-500 h-full rounded-full"
                    style={{ width: `${tf.importance * 100}%` }}
                  />
                </div>
                {tf.value !== undefined && (
                  <div className="text-[10px] text-slate-400">Current Measured Value: {tf.value}</div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
