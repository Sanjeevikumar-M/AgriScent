import React from 'react';
import { Activity, Cpu, Database, Wifi } from 'lucide-react';
import { DataSourceType } from '../types';

interface NavbarProps {
  dataSource: DataSourceType;
  wsConnected: boolean;
  activeDeviceId: string;
}

export const Navbar: React.FC<NavbarProps> = ({ dataSource, wsConnected, activeDeviceId }) => {
  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-40">
      <div className="flex items-center space-x-3">
        <div className="w-9 h-9 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 font-bold">
          🌱
        </div>
        <div>
          <h1 className="font-bold text-lg text-white tracking-wide flex items-center gap-2">
            AgriScent <span className="text-xs px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">v1.2 AI+IoT</span>
          </h1>
          <p className="text-xs text-slate-400">Plant VOC Monitoring & Stress Detection Platform</p>
        </div>
      </div>

      <div className="flex items-center space-x-4">
        {/* Scientific Data Source Badge */}
        <div className="flex items-center space-x-2 bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg text-xs">
          <Database className="w-3.5 h-3.5 text-slate-400" />
          <span className="text-slate-400">DATA SOURCE:</span>
          <span className={`font-semibold tracking-wider ${
            dataSource === 'FIELD' ? 'text-emerald-400' :
            dataSource === 'LABORATORY' ? 'text-amber-400' : 'text-cyan-400'
          }`}>
            {dataSource}
          </span>
        </div>

        {/* Live Device Status */}
        <div className="flex items-center space-x-2 bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg text-xs">
          <Cpu className="w-3.5 h-3.5 text-slate-400" />
          <span className="text-slate-300 font-mono">{activeDeviceId || 'AGRI-ESP32-001'}</span>
        </div>

        {/* WebSocket Stream Badge */}
        <div className="flex items-center space-x-2 bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg text-xs">
          <Wifi className={`w-3.5 h-3.5 ${wsConnected ? 'text-emerald-400 animate-pulse' : 'text-red-400'}`} />
          <span className="text-slate-300">{wsConnected ? 'LIVE STREAM' : 'DISCONNECTED'}</span>
        </div>
      </div>
    </header>
  );
};
