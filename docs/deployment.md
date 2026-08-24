# AgriScent Platform Deployment Guide

## Prerequisites

- Docker & Docker Compose
- Python 3.10+
- Node.js 18+ (for local frontend development)

## Option A: One-Command Docker Compose Deployment

```bash
# Clone repository
git clone https://github.com/Sanjeevikumar-M/Innohack.git
cd AgriScent

# Launch complete microservices stack
docker compose up --build -d
```

Services started:
- **Backend API**: `http://localhost:8000`
- **Swagger Docs**: `http://localhost:8000/docs`
- **React Dashboard**: `http://localhost:3000`
- **Mosquitto MQTT Broker**: `localhost:1883`
- **PostgreSQL Database**: `localhost:5432`
- **IoT Simulator**: Continuous background telemetry publisher

## Option B: Local Development Execution

```bash
# 1. Start Mosquitto MQTT Broker or Docker MQTT
docker run -d -p 1883:1883 eclipse-mosquitto:2.0

# 2. Run FastAPI Backend
uvicorn backend.app.main:app --reload --port 8000

# 3. Run Hardware Simulator in separate terminal
python -m simulator --scenario early_stress --interval 5

# 4. Run React Dashboard in separate terminal
cd frontend
npm install
npm run dev
```
