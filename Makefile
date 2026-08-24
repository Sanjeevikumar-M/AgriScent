.PHONY: help dev build train evaluate simulate test clean docker-up docker-down

help:
	@echo "AgriScent Platform Commands:"
	@echo "  make dev         - Run backend API and frontend dashboard locally"
	@echo "  make backend     - Run FastAPI backend server"
	@echo "  make frontend    - Run React Vite development dashboard"
	@echo "  make train       - Train AgriScent ML models"
	@echo "  make evaluate    - Benchmark ML models and generate reports"
	@echo "  make simulate    - Start IoT sensor telemetry simulator"
	@echo "  make test        - Run backend and ML test suites"
	@echo "  make docker-up   - Launch full Docker stack (backend, frontend, postgres, mosquitto)"
	@echo "  make docker-down - Tear down Docker stack"

backend:
	uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

train:
	python -m ml.src.train

evaluate:
	python -m ml.src.evaluate

simulate:
	python -m simulator.mqtt_publisher --scenario healthy --interval 5

test:
	pytest backend/tests/ ml/tests/ -v

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
