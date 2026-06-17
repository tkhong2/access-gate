"""
AccessGate Service — Smart Campus Operations Platform
Nhóm 5 / FIT4110 / Đại Nam University
"""
import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

from src.services.whitelist import load_whitelist
from src.services.mqtt_service import start_mqtt, stop_mqtt
from src.routes.health import router as health_router
from src.routes.access import router as access_router
from src.routes.gates import router as gates_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────────
    logger.info("=== AccessGate Service starting ===")
    load_whitelist()
    start_mqtt()
    yield
    # ── Shutdown ─────────────────────────────────────────────────────────────
    stop_mqtt()
    logger.info("=== AccessGate Service stopped ===")


app = FastAPI(
    title="AccessGate Service — Smart Campus",
    description="Nhận UID RFID từ HiveMQ, đối chiếu whitelist, publish kết quả. Cung cấp REST API cho Core Business.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(access_router)
app.include_router(gates_router)


@app.get("/", tags=["health"])
def root():
    return {
        "service": "access-gate",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
