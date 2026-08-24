import React from 'react';
import { AlertData } from '../types';
import { Bell, CheckCircle, AlertOctagon, AlertTriangle, Info } from 'lucide-react';
import { acknowledgeAlert } from '../services/api';

interface AlertsProps {
  alerts: AlertData[];
  onRefreshAlerts: () => void;
}

export const Alerts: React.FC<AlertsProps> = ({ alerts, onRefreshAlerts }) => {
  const handleAcknowledge = async (id: number) => {
    try {
      await acknowledgeAlert(id);
      onRefreshAlerts();
    } catch (e) {
      console.error("Failed to acknowledge alert:", e);
    }
  };

  const getSeverityBadge = (severity: string) => {
    switch (severity) {
      case 'CRITICAL':
        return <span className="px-2.5 py-1 rounded bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-bold flex items-center gap-1"><AlertOctagon className="w-3.5 h-3.5"/> CRITICAL</span>;
      case 'HIGH':
        return <span className="px-2.5 py-1 rounded bg-amber-500/20 text-amber-400 border border-amber-500/30 text-xs font-bold flex items-center gap-1"><AlertTriangle className="w-3.5 h-3.5"/> HIGH</span>;
      case 'WARNING':
        return <span className="px-2.5 py-1 rounded bg-yellow-500/20 text-yellow-400 border border-yellow-500/30 text-xs font-bold flex items-center gap-1"><AlertTriangle className="w-3.5 h-3.5"/> WARNING</span>;
      default:
        return <span className="px-2.5 py-1 rounded bg-blue-500/20 text-blue-400 border border-blue-500/30 text-xs font-bold flex items-center gap-1"><Info className="w-3.5 h-3.5"/> INFO</span>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Bell className="w-5 h-5 text-amber-400" />
            System Early Warnings & Alerts
          </h2>
          <p className="text-xs text-slate-400">Intelligent temporal confirmation stress alerts & sensor drift warnings</p>
        </div>
      </div>

      <div className="glass-card rounded-2xl border border-slate-800 overflow-hidden">
        {alerts.length === 0 ? (
          <div className="p-12 text-center text-slate-400 space-y-2">
            <CheckCircle className="w-10 h-10 text-emerald-400 mx-auto" />
            <p className="font-semibold text-slate-200">No Open System Alerts</p>
            <p className="text-xs">All IoT sensor devices operating normally within calibrated baselines.</p>
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {alerts.map((alert) => (
              <div key={alert.id} className="p-4 flex items-center justify-between hover:bg-slate-800/30 transition-all">
                <div className="space-y-1">
                  <div className="flex items-center space-x-3">
                    {getSeverityBadge(alert.severity)}
                    <span className="text-sm font-semibold text-white">{alert.title}</span>
                    <span className="text-xs font-mono text-slate-500">{alert.device_id}</span>
                  </div>
                  <p className="text-xs text-slate-300">{alert.message}</p>
                  <div className="text-[10px] text-slate-500">
                    Triggered: {new Date(alert.created_at).toLocaleString()}
                  </div>
                </div>

                <div>
                  {alert.status === 'OPEN' ? (
                    <button
                      onClick={() => handleAcknowledge(alert.id)}
                      className="px-3 py-1.5 rounded-lg bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 text-xs font-semibold hover:bg-emerald-500/30 transition-all"
                    >
                      Acknowledge
                    </button>
                  ) : (
                    <span className="text-xs font-semibold text-slate-500 uppercase">Acknowledged</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
