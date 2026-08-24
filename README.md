# AgriScent — AI + IoT Plant VOC Stress Monitoring Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-4-646CFF.svg)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6.svg)](https://www.typescriptlang.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)

> **A real-time IoT electronic-nose (e-nose) platform that captures plant Volatile Organic Compound (VOC) emission patterns and environmental context, processes multi-sensor MOS arrays, applies Machine Learning for early stress diagnosis, and streams predictions with Explainable AI (XAI) feature attribution to a live interactive dashboard.**

---

## 🚀 Key Features

- **🌸 Multi-Gas Volatile Sensor Array**: Processes real-time analog signals from a 5-sensor Metal-Oxide Semiconductor (MOS) array:
  - **MQ-3**: Green Leaf Volatiles (GLVs), Ethanol, Alcohols
  - **MQ-135**: CO2, Ammonia, General Plant Stress Volatiles
  - **MQ-136**: Hydrogen Sulfide, Wounding & Fungal Attack Signatures
  - **MQ-7**: Carbon Monoxide, Ester Biomarkers
  - **MQ-138**: Benzene, Solvents, Aromatics
- **🧠 Machine Learning & Explainable AI (XAI)**:
  - Feature extraction engineering (cross-sensor ratios `MQ-3/MQ-138`, composite indices: `disease_voc_index`, `pest_voc_index`, `drought_risk_index`).
  - Pre-trained Random Forest model for 5-class plant health prediction (`healthy`, `early_stress`, `disease`, `pest`, `drought_stress`, `ripening`).
  - Feature importance attribution displayed live on the dashboard.
- **⚡ Real-Time High-Throughput Streaming**:
  - Live WebSocket broadcast bridge between FastAPI backend and React frontend dashboard.
  - Automatic reconnection handling and sub-second visual updates.
- **📡 Dual-Mode Fault-Tolerant IoT Architecture**:
  - Supports both **MQTT (Mosquitto broker)** and automatic **HTTP REST fallback** for zero-dependency local execution on Windows/macOS/Linux.
- **🔬 Scientific Multi-Tier Tagging**:
  - Strict classification of datasets into `SIMULATED`, `LABORATORY`, and `FIELD` sources.

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph Hardware Layer
        A[Plant VOC & Environment] --> B[MQ-3, MQ-135, MQ-136, MQ-7, MQ-138]
        A --> C[DHT22 Temp/Humidity, Soil Moisture, Light]
        B --> D[ESP32 Microcontroller]
        C --> D
    end

    subgraph Communication & Ingestion
        D -->|MQTT agriscent/device/+/telemetry| E[Mosquitto MQTT Broker]
        D -->|HTTP REST Fallback| F[FastAPI Backend /api/v1/sensors/telemetry]
        E --> F
    end

    subgraph Processing & Machine Learning
        F --> G[Pydantic Validation & Signal Preprocessor]
        G --> H[(SQLite / PostgreSQL DB)]
        G --> I[Feature Extraction Engine]
        I --> J[Random Forest ML Model rf-v1.2]
        J --> K[Prediction & Probability Vector]
        K --> L[Stress Risk & Alert Evaluator]
    end

    subgraph Real-Time Delivery & Visualization
        K --> M[WebSocket Manager /ws/live]
        L --> M
        M --> N[React 18 + Vite + Tailwind Dashboard]
        N --> O[Interactive XAI Feature Attribution & Graphs]
    end
```

---

## 🔄 Real-Time Data Pipeline & ML Inference

```mermaid
sequenceDiagram
    autonumber
    participant ESP as ESP32 / Hardware Simulator
    participant API as FastAPI Backend
    participant DB as Database (SQLite/PostgreSQL)
    participant ML as ML Inference Engine
    participant WS as WebSocket Manager
    participant UI as React Dashboard

    ESP->>API: Send Sensor Telemetry (MQTT or HTTP POST)
    API->>DB: Store Raw Sensor Readings
    API->>ML: Extract Cross-Sensor Ratios & Run Random Forest Model
    ML-->>API: Return Classification, Probabilities & Top Feature Attributions
    API->>DB: Record ML Prediction Result
    API->>WS: Broadcast Live Telemetry Packet over /ws/live
    WS-->>UI: Real-Time UI Update (Telemetry Charts, Risk Level, XAI Attribution)
```

---

## 📁 Project Repository Structure

```
AgriScent/
├── README.md                  # Comprehensive Project Documentation
├── LICENSE                    # MIT License
├── .gitignore                 # Version Control Ignore Rules
├── docker-compose.yml         # Container Orchestration Spec
├── Makefile                   # Quick-execution Command Shortcuts
├── firmware/                  # ESP32 Microcontroller Code
│   └── esp32/
│       ├── platformio.ini     # PlatformIO Environment Settings
│       └── src/               # ESP32 C++ Sensor Sampling Code
├── backend/                   # FastAPI Backend Application
│   ├── app/
│   │   ├── main.py            # Application Lifespan & Routers
│   │   ├── api/               # REST Endpoints & WebSocket Handler
│   │   ├── core/              # Configs & Logging
│   │   ├── db/                # SQLAlchemy Models & Sessions
│   │   ├── ml/                # ML Pipeline & Model Loader
│   │   ├── schemas/           # Pydantic Schemas
│   │   └── services/          # Business Logic & MQTT Handler
│   ├── tests/                 # Pytest Test Suites
│   └── requirements.txt       # Backend Python Dependencies
├── ml/                        # Machine Learning Pipeline
│   ├── configs/               # Model Configuration YAMLs
│   ├── data/                  # Raw & Processed Multi-Tier Datasets
│   ├── models/                # Production Joblib Model Binaries
│   └── src/                   # Data Loader, Training & Evaluation
├── simulator/                 # Hardware Telemetry Simulator
│   ├── sensor_simulator.py    # Realistic Time-Series Noise Generator
│   ├── scenario_generator.py  # Botanical Stress Profile Definitions
│   └── mqtt_publisher.py      # Dual-mode MQTT / HTTP REST Publisher
└── frontend/                  # React + Vite + TypeScript Dashboard
    ├── src/
    │   ├── components/        # Reusable UI Widgets & Navbar
    │   ├── pages/             # Live Monitoring, AI Analysis, Experiments
    │   ├── services/          # REST & WebSocket Clients
    │   └── types/             # TypeScript Type Definitions
    ├── package.json           # Frontend Dependencies
    └── tsconfig.json          # TypeScript Compiler Configuration
```

---

## ⚙️ Quick Start Guide

### Prerequisites
- **Python**: 3.10 or higher
- **Node.js**: 18.0 or higher
- **Git**: Installed

---

### Step 1: Clone Repository & Navigate

```bash
git clone https://github.com/Sanjeevikumar-M/AgriScent.git
cd AgriScent
```

---

### Step 2: Set Up Backend

```bash
# 1. Install dependencies
pip install -r backend/requirements.txt

# 2. Train the active ML model (optional, pre-trained model included)
python -m ml.src.train

# 3. Launch FastAPI backend
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```
> 📍 **API Documentation**: Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.

---

### Step 3: Launch Hardware Telemetry Simulator

In a new terminal window:
```bash
python -m simulator.mqtt_publisher --scenario healthy --interval 2
```
> 💡 *Note: The simulator automatically detects if an MQTT broker is running. If not, it streams live telemetry directly via HTTP REST to port 8000!*

Available simulation scenarios:
- `healthy`: Normal botanical baseline
- `early_stress`: Pre-symptomatic stress indication
- `disease`: Pathogen / Fungal VOC spike
- `pest`: Insect wounding volatile release
- `drought`: Severe water deficit stress
- `recovery`: Post-treatment recovery signal

---

### Step 4: Run React Frontend Dashboard

In a third terminal window:
```bash
cd frontend
npm install
npm run dev
```
> 📍 **Dashboard URL**: Open [http://localhost:3000](http://localhost:3000) (or `http://localhost:5173`).

---

### Alternative Option: Launch Full Stack via Docker Compose

```bash
docker compose up --build
```

---

## 📊 REST API Reference Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service health status & active model version |
| `GET` | `/api/v1/devices` | List registered IoT electronic-nose devices |
| `GET` | `/api/v1/sensors/latest` | Retrieve latest MOS array telemetry readings |
| `POST` | `/api/v1/sensors/telemetry` | Direct REST telemetry ingestion endpoint |
| `GET` | `/api/v1/predictions/latest`| Latest AI classification & probability vector |
| `GET` | `/api/v1/alerts` | Active stress warning alerts |
| `POST` | `/api/v1/alerts/{id}/acknowledge` | Acknowledge active alert |
| `GET` | `/api/v1/experiments` | List controlled trial experiments |
| `POST` | `/api/v1/experiments` | Register new botanical trial |
| `WS` | `/ws/live` | Real-time live telemetry WebSocket broadcast |

---

## ⚡ Hardware & Pinout Specifications

| Component | Type | ESP32 Pin | Function |
| :--- | :--- | :--- | :--- |
| **MQ-3** | MOS Sensor | GPIO 36 (VP) | Ethanol / Green Leaf Volatiles |
| **MQ-135**| MOS Sensor | GPIO 39 (VN) | General Stress & CO2 |
| **MQ-136**| MOS Sensor | GPIO 34 | Hydrogen Sulfide / Pathogen VOC |
| **MQ-7**  | MOS Sensor | GPIO 35 | Carbon Monoxide / Esters |
| **MQ-138**| MOS Sensor | GPIO 32 | Aromatics & Solvents |
| **DHT22** | Digital | GPIO 4 | Ambient Temperature & Relative Humidity |
| **Soil Moisture** | Capacitive | GPIO 33 | Soil Moisture % |
| **LDR**   | Analog | GPIO 25 | Solar Lux |

---

## 📜 Scientific Integrity & Ethics

To maintain publication and research credibility:
1. All sensor readings carry an explicit `data_source` metadata tag (`SIMULATED`, `LABORATORY`, or `FIELD`).
2. Synthetic simulator data is never mixed into laboratory training datasets without explicit metadata labeling.

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.
