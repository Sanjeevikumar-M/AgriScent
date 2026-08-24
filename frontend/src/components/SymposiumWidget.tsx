import React, { useState } from 'react';
import { Play, Sparkles } from 'lucide-react';

interface SymposiumWidgetProps {
  onTriggerScenario: (scenario: string) => void;
}

export const SymposiumWidget: React.FC<SymposiumWidgetProps> = ({ onTriggerScenario }) => {
  const [selected, setSelected] = useState('healthy');

  const scenarios = [
    { id: 'healthy', label: 'Healthy Baseline', color: 'border-emerald-500/40 text-emerald-400 bg-emerald-500/10' },
    { id: 'early_stress', label: 'Early Pre-Symptomatic', color: 'border-yellow-500/40 text-yellow-400 bg-yellow-500/10' },
    { id: 'disease', label: 'Disease VOC Spike', color: 'border-red-500/40 text-red-400 bg-red-500/10' },
    { id: 'pest', label: 'Pest Attack Wounding', color: 'border-purple-500/40 text-purple-400 bg-purple-500/10' },
    { id: 'drought', label: 'Severe Drought Stress', color: 'border-amber-500/40 text-amber-400 bg-amber-500/10' },
    { id: 'recovery', label: 'Post-Treatment Recovery', color: 'border-cyan-500/40 text-cyan-400 bg-cyan-500/10' },
  ];

  const handleRun = (id: string) => {
    setSelected(id);
    onTriggerScenario(id);
  };

  return (
    <div className="glass-card p-4 rounded-xl border border-slate-800 space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-4 h-4 text-emerald-400" />
          <h3 className="font-semibold text-sm text-slate-200">Symposium Live Demo Switcher</h3>
        </div>
        <span className="text-xs text-slate-400">Interactive Hardware Scenario Simulator</span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-6 gap-2">
        {scenarios.map((sc) => (
          <button
            key={sc.id}
            onClick={() => handleRun(sc.id)}
            className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all flex items-center justify-between ${
              selected === sc.id
                ? `${sc.color} ring-1 ring-emerald-500`
                : 'border-slate-800 bg-slate-900/50 text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <span>{sc.label}</span>
            {selected === sc.id && <Play className="w-3 h-3 fill-current" />}
          </button>
        ))}
      </div>
    </div>
  );
};
