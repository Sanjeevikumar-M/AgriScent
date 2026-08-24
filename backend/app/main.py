import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.db.database import engine, Base
from backend.app.api.websocket import ws_manager
from backend.app.services.mqtt_service import mqtt_service
from backend.app.ml.inference import inference_engine_singleton

# Import routers
from backend.app.api.routes import health, devices, sensors, predictions, alerts, experiments, statistics

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing AgriScent Database Tables...")
    Base.metadata.create_all(bind=engine)

    logger.info("Pre-warming Machine Learning Production Model...")
    _ = inference_engine_singleton.predict(
        {'mq3': 200, 'mq135': 150, 'mq136': 180, 'mq7': 120, 'mq138': 160},
        {'temperature': 25, 'humidity': 60, 'soil_moisture': 45, 'light_intensity': 800}
    )

    # Setup MQTT broadcast bridge to WebSocket
    main_loop = asyncio.get_running_loop()
    def ws_broadcast_bridge(packet: dict):
        asyncio.run_coroutine_threadsafe(ws_manager.broadcast(packet), main_loop)

    mqtt_service.register_broadcast_callback(ws_broadcast_bridge)
    mqtt_service.connect()

    yield

    logger.info("Shutting down AgriScent Backend Service...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Enable CORS for React Frontend Development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register V1 Routers
api_v1 = settings.API_V1_STR
app.include_router(health.router, prefix=api_v1, tags=["Health"])
app.include_router(devices.router, prefix=api_v1, tags=["Devices"])
app.include_router(sensors.router, prefix=api_v1, tags=["Sensors"])
app.include_router(predictions.router, prefix=api_v1, tags=["Predictions"])
app.include_router(alerts.router, prefix=api_v1, tags=["Alerts"])
app.include_router(experiments.router, prefix=api_v1, tags=["Experiments"])
app.include_router(statistics.router, prefix=api_v1, tags=["Statistics"])

@app.websocket("/ws/live")
async def websocket_live_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep-alive loop receiving client pings if needed
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)
