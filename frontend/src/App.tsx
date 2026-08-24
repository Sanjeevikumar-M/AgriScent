import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { SymposiumWidget } from './components/SymposiumWidget';
import { Overview } from './pages/Overview';
import { LiveMonitoring } from './pages/LiveMonitoring';
import { AiAnalysis } from './pages/AiAnalysis';
import { Alerts } from './pages/Alerts';
import { HistoricalAnalytics } from './pages/HistoricalAnalytics';
import { Experiments } from './pages/Experiments';
import { TelemetryPacket, AlertData, DataSourceType } from './types';
import { telemetryWS } from './services/websocket';
import { fetchAlerts, fetchLatestSensors, fetchLatestPrediction } from './services/api';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [currentTelemetry, setCurrentTelemetry] = useState<TelemetryPacket | null>(null);
  const [history, setHistory] = useState<TelemetryPacket[]>([]);
  const [alerts, setAlerts] = useState<AlertData[]>([]);
  const [wsConnected, setWsConnected] = useState(true);
  const [dataSource, setDataSource] = useState<DataSourceType>('SIMULATED');

  const loadAlerts = async () => {
    try {
      const data = await fetchAlerts();
      setAlerts(data);
    } catch (e) {
      console.error('Failed to load alerts:', e);
    }
  };

  useEffect(() => {
    loadAlerts();
    telemetryWS.connect();

    const unsubscribe = telemetryWS.subscribe((packet) => {
      setWsConnected(true);
      setCurrentTelemetry(packet);
      if (packet.data_source) setDataSource(packet.data_source);
      
      setHistory((prev) => {
        const updated = [...prev, packet];
        return updated.slice(-50); // Keep last 50 telemetry points
      });

      if (packet.alert) {
        loadAlerts();
      }
    });

    return () => {
      unsubscribe();
      telemetryWS.disconnect();
    };
  }, []);

  const triggerScenario = async (scenario: string) => {
    console.log(`Triggering symposium scenario: ${scenario}`);
    // Optional REST call to simulator runner if active
  };

  const openAlertsCount = alerts.filter((a) => a.status === 'OPEN').length;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar
        dataSource={dataSource}
        wsConnected={wsConnected}
        activeDeviceId={currentTelemetry?.device_id || 'AGRI-ESP32-001'}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          openAlertsCount={openAlertsCount}
        />

        <main className="flex-1 p-6 overflow-y-auto max-w-7xl mx-auto space-y-6">
          {/* Symposium Scenario Control Widget */}
          <SymposiumWidget onTriggerScenario={triggerScenario} />

          {/* Active Tab View */}
          {activeTab === 'overview' && <Overview telemetry={currentTelemetry} alerts={alerts} />}
          {activeTab === 'live' && <LiveMonitoring history={history} />}
          {activeTab === 'analysis' && <AiAnalysis telemetry={currentTelemetry} />}
          {activeTab === 'alerts' && <Alerts alerts={alerts} onRefreshAlerts={loadAlerts} />}
          {activeTab === 'analytics' && <HistoricalAnalytics />}
          {activeTab === 'experiments' && <Experiments />}
        </main>
      </div>
    </div>
  );
};

export default App;
