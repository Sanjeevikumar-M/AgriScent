import React, { useState, useEffect } from 'react';
import { ExperimentItem, DataSourceType } from '../types';
import { fetchExperiments, createExperiment } from '../services/api';
import { FlaskConical, Plus } from 'lucide-react';

export const Experiments: React.FC = () => {
  const [experiments, setExperiments] = useState<ExperimentItem[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState<{
    experiment_id: string;
    title: string;
    crop: string;
    plant_id: string;
    treatment: string;
    data_source: DataSourceType;
    notes: string;
  }>({
    experiment_id: 'EXP-2026-TOMATO-02',
    title: 'Pathogen Inoculation VOC Signature Trial',
    crop: 'Tomato',
    plant_id: 'TOM-P14',
    treatment: 'Fungal Spore Spray',
    data_source: 'LABORATORY',
    notes: 'Controlled chamber evaluation'
  });

  const loadExps = async () => {
    try {
      const list = await fetchExperiments();
      setExperiments(list);
    } catch (e) {
      console.error('Failed to load experiments:', e);
    }
  };

  useEffect(() => {
    loadExps();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createExperiment(formData);
      setShowModal(false);
      loadExps();
    } catch (err) {
      console.error('Failed to create experiment:', err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <FlaskConical className="w-5 h-5 text-purple-400" />
            Research Trial Experiment Mode
          </h2>
          <p className="text-xs text-slate-400">Record and correlate VOC sensor telemetry with controlled botanical treatments</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs rounded-xl flex items-center gap-2 transition-all"
        >
          <Plus className="w-4 h-4" /> New Trial Experiment
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {experiments.map((exp) => (
          <div key={exp.id} className="glass-card p-5 rounded-2xl border border-slate-800 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold text-purple-400">{exp.experiment_id}</span>
              <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 text-[10px] font-bold">
                {exp.status}
              </span>
            </div>
            <h3 className="font-bold text-slate-200 text-sm">{exp.title}</h3>
            <div className="grid grid-cols-2 gap-2 text-xs text-slate-400 pt-1">
              <div>Crop: <strong className="text-slate-200">{exp.crop}</strong></div>
              <div>Plant ID: <strong className="text-slate-200">{exp.plant_id}</strong></div>
              <div>Treatment: <strong className="text-slate-200">{exp.treatment}</strong></div>
              <div>Tier: <strong className="text-amber-400">{exp.data_source}</strong></div>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="glass-card p-6 rounded-2xl border border-slate-700 max-w-md w-full space-y-4">
            <h3 className="text-lg font-bold text-white">Create New Research Experiment</h3>
            <form onSubmit={handleSubmit} className="space-y-3 text-xs">
              <div>
                <label className="block text-slate-400 mb-1">Experiment ID</label>
                <input
                  type="text"
                  value={formData.experiment_id}
                  onChange={(e) => setFormData({ ...formData, experiment_id: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white"
                />
              </div>
              <div>
                <label className="block text-slate-400 mb-1">Trial Title</label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white"
                />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-slate-400 mb-1">Crop</label>
                  <input
                    type="text"
                    value={formData.crop}
                    onChange={(e) => setFormData({ ...formData, crop: e.target.value })}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 mb-1">Plant ID</label>
                  <input
                    type="text"
                    value={formData.plant_id}
                    onChange={(e) => setFormData({ ...formData, plant_id: e.target.value })}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>
              <div>
                <label className="block text-slate-400 mb-1">Botanical Treatment</label>
                <input
                  type="text"
                  value={formData.treatment}
                  onChange={(e) => setFormData({ ...formData, treatment: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white"
                />
              </div>

              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 bg-slate-800 text-slate-300 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded-lg"
                >
                  Save Trial
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
