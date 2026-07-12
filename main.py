"""
Application entrypoint for the Edge AI Safety Intelligence Backend.

Wires together the Arduino serial manager, mobile WebSocket gateway, RAG
knowledge base, and the orchestration pipeline, then exposes a FastAPI app
with a `/ws/mobile` WebSocket endpoint and REST endpoints for health and
incident inspection.

Run with:
    uvicorn main:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from arduino.serial_manager import ArduinoSerialManager
from config.settings import settings
from database.session import init_db
from models.arduino_models import ArduinoSensorReading
from rag.seed_documents import seed_knowledge_base
from services.api_routes import register_dashboard_ws_route, register_mobile_ws_route, router as api_router
from services.mobile_gateway import MobileWebSocketGateway
from services.pipeline import SafetyPipeline
from utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting {} (env={})", settings.app_name, settings.app_env)

    # --- Database ---
    await init_db()

    # --- RAG knowledge base ---
    try:
        seed_knowledge_base()
    except Exception as exc:  # noqa: BLE001
        logger.warning("RAG seeding skipped/failed (will retry on first query): {}", exc)

    # --- Arduino serial manager ---
    arduino_queue: asyncio.Queue[ArduinoSensorReading] = asyncio.Queue()
    serial_manager = ArduinoSerialManager(reading_queue=arduino_queue)
    await serial_manager.start()

    # --- Orchestration pipeline ---
    pipeline = SafetyPipeline(serial_manager=serial_manager)
    await pipeline.start()

    # --- Mobile WebSocket gateway (feeds the pipeline's mobile queue) ---
    mobile_gateway = MobileWebSocketGateway(payload_queue=pipeline.mobile_queue)

    # Expose shared components on app.state for route handlers
    app.state.serial_manager = serial_manager
    app.state.pipeline = pipeline
    app.state.mobile_gateway = mobile_gateway

    logger.success("Edge AI Safety Backend is up and running.")

    yield

    # --- Shutdown ---
    logger.info("Shutting down...")
    await pipeline.stop()
    await serial_manager.stop()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Edge AI Safety Intelligence Backend",
        description=(
            "Offline edge safety platform fusing Arduino sensor data and mobile AI "
            "detections, reasoning via a local Gemma LLM with RAG-grounded knowledge, "
            "and triggering automated safety actions."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    register_mobile_ws_route(app, settings.mobile_ws_path)
    register_dashboard_ws_route(app)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=False)
