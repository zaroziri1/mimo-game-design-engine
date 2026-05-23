"""
Game Design API router.

Exposes endpoints for each individual agent and for full pipeline execution.
All endpoints receive the kernel via app.state.
"""

from __future__ import annotations

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

router = APIRouter()


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------

class DesignRequest(BaseModel):
    """Generic design request payload."""
    theme: str = Field(default="fantasy", description="Game theme (fantasy, cyberpunk, horror, etc.)")
    genre: str = Field(default="action-rpg", description="Game genre")
    target_platform: str = Field(default="pc", description="Target platform")
    constraints: list[str] = Field(default_factory=list, description="Design constraints")
    level_count: int = Field(default=8, ge=1, le=50, description="Number of levels to generate")
    character_count: int = Field(default=4, ge=1, le=20, description="Number of character archetypes")


class PipelineRequest(BaseModel):
    """Pipeline execution request."""
    theme: str = Field(default="fantasy")
    genre: str = Field(default="action-rpg")
    target_platform: str = Field(default="pc")
    constraints: list[str] = Field(default_factory=list)
    level_count: int = Field(default=8, ge=1, le=50)
    character_count: int = Field(default=4, ge=1, le=20)
    agents: list[str] | None = Field(default=None, description="Specific agents to run (null = all)")


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _get_kernel(request: Request):
    return request.app.state.kernel


# ---------------------------------------------------------------------------
# Kernel endpoints
# ---------------------------------------------------------------------------

@router.get("/kernel/status")
async def kernel_status(request: Request):
    """Return kernel and agent statuses."""
    kernel = _get_kernel(request)
    return kernel.get_status()


@router.post("/kernel/pipeline")
async def run_pipeline(request: Request, body: PipelineRequest):
    """Execute the full design pipeline or a subset of agents."""
    kernel = _get_kernel(request)
    payload = body.model_dump()
    agent_names = payload.pop("agents")
    run = await kernel.execute_pipeline(payload, agent_names=agent_names)

    # Collect outputs from completed stages
    results = {}
    for stage in run.stages:
        if stage.output_data:
            results[stage.agent_name] = stage.output_data

    return {
        "run_id": run.run_id,
        "status": run.status,
        "stages": [
            {"agent": s.agent_name, "status": s.status.value, "error": s.error}
            for s in run.stages
        ],
        "results": results,
    }


# ---------------------------------------------------------------------------
# Individual agent endpoints
# ---------------------------------------------------------------------------

@router.post("/concept")
async def run_concept(request: Request, body: DesignRequest):
    """Generate a game concept."""
    kernel = _get_kernel(request)
    result = await kernel.execute_agent("concept", body.model_dump())
    return {"status": "ok", "agent": "concept", "result": result}


@router.post("/level")
async def run_level(request: Request, body: DesignRequest):
    """Generate level designs."""
    kernel = _get_kernel(request)
    # Run concept first if not already available
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    task = {**body.model_dump(), **concept_result}
    result = await kernel.execute_agent("level", task)
    return {"status": "ok", "agent": "level", "result": result}


@router.post("/character")
async def run_character(request: Request, body: DesignRequest):
    """Generate character designs."""
    kernel = _get_kernel(request)
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    task = {**body.model_dump(), **concept_result}
    result = await kernel.execute_agent("character", task)
    return {"status": "ok", "agent": "character", "result": result}


@router.post("/narrative")
async def run_narrative(request: Request, body: DesignRequest):
    """Generate narrative design."""
    kernel = _get_kernel(request)
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    task = {**body.model_dump(), **concept_result}
    result = await kernel.execute_agent("narrative", task)
    return {"status": "ok", "agent": "narrative", "result": result}


@router.post("/art-prompt")
async def run_art_prompt(request: Request, body: DesignRequest):
    """Generate art direction documents."""
    kernel = _get_kernel(request)
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    level_result = await kernel.execute_agent("level", {**body.model_dump(), **concept_result})
    character_result = await kernel.execute_agent("character", {**body.model_dump(), **concept_result})
    task = {**body.model_dump(), **concept_result, **level_result, **character_result}
    result = await kernel.execute_agent("art_prompt", task)
    return {"status": "ok", "agent": "art_prompt", "result": result}


@router.post("/qa")
async def run_qa(request: Request, body: DesignRequest):
    """Run QA analysis on generated designs."""
    kernel = _get_kernel(request)
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    level_result = await kernel.execute_agent("level", {**body.model_dump(), **concept_result})
    character_result = await kernel.execute_agent("character", {**body.model_dump(), **concept_result})
    narrative_result = await kernel.execute_agent("narrative", {**body.model_dump(), **concept_result})
    task = {**body.model_dump(), **concept_result, **level_result, **character_result, **narrative_result}
    result = await kernel.execute_agent("qa", task)
    return {"status": "ok", "agent": "qa", "result": result}


@router.post("/monetization")
async def run_monetization(request: Request, body: DesignRequest):
    """Generate monetization strategy."""
    kernel = _get_kernel(request)
    concept_result = await kernel.execute_agent("concept", body.model_dump())
    character_result = await kernel.execute_agent("character", {**body.model_dump(), **concept_result})
    task = {**body.model_dump(), **concept_result, **character_result}
    result = await kernel.execute_agent("monetization", task)
    return {"status": "ok", "agent": "monetization", "result": result}
