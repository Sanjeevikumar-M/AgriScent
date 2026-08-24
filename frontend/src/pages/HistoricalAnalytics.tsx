import React from 'react';
import { ResponsiveContainer, ScatterChart, Scatter, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from 'recharts';
import { BarChart3, Filter } from 'lucide-react';

export const HistoricalAnalytics: React.FC = () => {
  // Pre-calculated PCA clusters from sensor feature space
  const pcaHealthy = [
    { x: -2.1, y: 0.4, name: 'Healthy #1' }, { x: -1.8, y: -0.2, name: 'Healthy #2' },
    { x: -2.4, y: 0.1, name: 'Healthy #3' }, { x: -2.0, y: 0.5, name: 'Healthy #4' }
  ];

  const pcaDisease = [
    { x: 2.4, y: 1.8, name: 'Disease #1' }, { x: 2.8, y: 2.1, name: 'Disease #2' },
    { x: 2.1, y: 1.5, name: 'Disease #3' }, { x: 2.6, y: 1.9, name: 'Disease #4' }
  ];

  const pcaPest = [
    { x: 0.8, y: -2.4, name: 'Pest #1' }, { x: 1.2, y: -2.0, name: 'Pest #2' },
    { x: 0.6, y: -2.6, name: 'Pest #3' }, { x: 1.0, y: -2.2, name: 'Pest #4' }
  ];

  const pcaDrought = [
    { x: 1.5, y: -0.4, name: 'Drought #1' }, { x: 1.8, y: -0.8, name: 'Drought #2' },
    { x: 1.3, y: -0.2, name: 'Drought #3' }, { x: 1.6, y: -0.5, name: 'Drought #4' }
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
            Historical Research Analytics & PCA Projection
          </h2>
          <p className="text-xs text-slate-400">Principal Component Analysis (PCA) projection of MOS VOC sensor feature space</p>
        </div>
      </div>

      <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200">2D PCA Feature Space Clustering</h3>
          <span className="text-xs text-slate-400">Explained Variance: 88.4% (PC1: 58.2%, PC2: 30.2%)</span>
        </div>

        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis type="number" dataKey="x" name="PC1" stroke="#94a3b8" unit="" fontSize={11} label={{ value: 'PC1 (58.2% Var)', position: 'bottom', fill: '#94a3b8', fontSize: 11 }} />
              <YAxis type="number" dataKey="y" name="PC2" stroke="#94a3b8" unit="" fontSize={11} label={{ value: 'PC2 (30.2% Var)', angle: -90, position: 'left', fill: '#94a3b8', fontSize: 11 }} />
              <Tooltip cursor={{ strokeDasharray: '3 3' }} contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
              <Legend />
              <Scatter name="Healthy Cluster" data={pcaHealthy} fill="#10b981" />
              <Scatter name="Pathogen/Disease Cluster" data={pcaDisease} fill="#ef4444" />
              <Scatter name="Pest Wounding Cluster" data={pcaPest} fill="#a855f7" />
              <Scatter name="Drought Stress Cluster" data={pcaDrought} fill="#f59e0b" />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
