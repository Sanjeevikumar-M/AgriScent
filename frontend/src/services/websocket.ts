import { TelemetryPacket } from '../types';

const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000/ws/live';

export class TelemetryWebSocketService {
  private socket: WebSocket | null = null;
  private listeners: ((packet: TelemetryPacket) => void)[] = [];
  private reconnectInterval = 3000;

  connect() {
    try {
      this.socket = new WebSocket(WS_BASE_URL);

      this.socket.onopen = () => {
        console.log('✅ WebSocket Connected to AgriScent Backend Live Stream');
      };

      this.socket.onmessage = (event) => {
        try {
          const packet: TelemetryPacket = JSON.parse(event.data);
          this.listeners.forEach((callback) => callback(packet));
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
        }
      };

      this.socket.onclose = () => {
        console.warn('⚠️ WebSocket Disconnected. Retrying connection in 3s...');
        setTimeout(() => this.connect(), this.reconnectInterval);
      };

      this.socket.onerror = (err) => {
        console.error('WebSocket Error:', err);
      };
    } catch (e) {
      console.error('WebSocket Exception:', e);
      setTimeout(() => this.connect(), this.reconnectInterval);
    }
  }

  subscribe(callback: (packet: TelemetryPacket) => void) {
    this.listeners.push(callback);
    return () => {
      this.listeners = this.listeners.filter((cb) => cb !== callback);
    };
  }

  disconnect() {
    if (this.socket) {
      this.socket.close();
    }
  }
}

export const telemetryWS = new TelemetryWebSocketService();
