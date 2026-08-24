import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db.database import Base, engine

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield

def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

def test_list_devices_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/v1/devices")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

def test_statistics_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/v1/statistics")
        assert response.status_code == 200
        data = response.json()
        assert "total_sensor_readings" in data
        assert "total_devices" in data
