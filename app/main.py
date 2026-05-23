"""
MiMo Game Design Engine — FastAPI application entry point.

Initializes the AgentKernel, registers all agents, and exposes REST endpoints
for individual agent execution and full pipeline orchestration.
"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from app.kernel.agent_kernel import AgentKernel
from app.agents.concept_agent import ConceptAgent
from app.agents.level_agent import LevelAgent
from app.agents.character_agent import CharacterAgent
from app.agents.narrative_agent import NarrativeAgent
from app.agents.art_prompt_agent import ArtPromptAgent
from app.agents.qa_agent import QAAgent
from app.agents.monetization_agent import MonetizationAgent
from app.routers.game_design import router as game_design_router
from config.settings import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# Global kernel instance — initialized at startup
kernel: AgentKernel | None = None


def create_kernel() -> AgentKernel:
    """Build and populate the AgentKernel with all agents."""
    k = AgentKernel()
    k.register_agent("concept", ConceptAgent(k))
    k.register_agent("level", LevelAgent(k))
    k.register_agent("character", CharacterAgent(k))
    k.register_agent("narrative", NarrativeAgent(k))
    k.register_agent("art_prompt", ArtPromptAgent(k))
    k.register_agent("qa", QAAgent(k))
    k.register_agent("monetization", MonetizationAgent(k))
    return k


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    global kernel
    kernel = create_kernel()
    app.state.kernel = kernel
    logger.info("AgentKernel initialized with %d agents", len(kernel.list_agents()))
    yield
    logger.info("Shutting down MiMo Game Design Engine")


settings = get_settings()

app = FastAPI(
    title="MiMo Game Design Engine",
    description="LLM-powered multi-agent game design engine",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(game_design_router, prefix="/api/v1", tags=["game-design"])


@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {
        "status": "healthy",
        "service": "mimo-game-design-engine",
        "timestamp": time.time(),
        "version": "1.0.0",
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def serve_dashboard():
    """Serve the static dashboard HTML."""
    dashboard_path = Path(__file__).resolve().parent.parent / "dashboard" / "index.html"
    if dashboard_path.exists():
        return HTMLResponse(content=dashboard_path.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Dashboard not found</h1>", status_code=404)
