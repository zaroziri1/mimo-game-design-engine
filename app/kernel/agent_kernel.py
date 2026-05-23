"""
AgentKernel — Central orchestration engine for the MiMo Game Design Engine.

The kernel manages agent registration, pipeline execution, event routing,
and runtime status. All agents communicate through the kernel's internal
event bus, enabling decoupled inter-agent messaging.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Coroutine

logger = logging.getLogger(__name__)


class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"


class PipelineStageStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class AgentInfo:
    """Runtime metadata for a registered agent."""
    name: str
    agent: Any
    status: AgentStatus = AgentStatus.IDLE
    last_run: float | None = None
    last_duration: float | None = None
    last_error: str | None = None
    run_count: int = 0


@dataclass
class PipelineStage:
    """A single stage within a pipeline run."""
    agent_name: str
    status: PipelineStageStatus = PipelineStageStatus.PENDING
    input_data: dict | None = None
    output_data: dict | None = None
    error: str | None = None
    started_at: float | None = None
    finished_at: float | None = None


@dataclass
class PipelineRun:
    """Tracks a full pipeline execution."""
    run_id: str
    request: dict
    stages: list[PipelineStage] = field(default_factory=list)
    status: str = "running"
    started_at: float = field(default_factory=time.time)
    finished_at: float | None = None


EventHandler = Callable[[dict], Coroutine[Any, Any, None]]


class AgentKernel:
    """
    Central kernel that owns all agents and orchestrates execution.

    Responsibilities:
      - Agent lifecycle (register / deregister / query status)
      - Pipeline execution (sequential agent invocation with data threading)
      - Event bus (publish / subscribe for decoupled agent communication)
    """

    def __init__(self) -> None:
        self._agents: dict[str, AgentInfo] = {}
        self._event_handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._pipeline_runs: dict[str, PipelineRun] = {}
        self._pipeline_order: list[str] = []
        logger.info("AgentKernel initialized")

    # ------------------------------------------------------------------
    # Agent management
    # ------------------------------------------------------------------

    def register_agent(self, name: str, agent: Any) -> None:
        """Register an agent with the kernel."""
        if name in self._agents:
            raise ValueError(f"Agent '{name}' is already registered")
        self._agents[name] = AgentInfo(name=name, agent=agent)
        self._pipeline_order.append(name)
        logger.info("Registered agent: %s", name)

    def deregister_agent(self, name: str) -> None:
        """Remove an agent from the kernel."""
        if name not in self._agents:
            raise KeyError(f"Agent '{name}' is not registered")
        del self._agents[name]
        self._pipeline_order = [n for n in self._pipeline_order if n != name]
        logger.info("Deregistered agent: %s", name)

    def get_agent(self, name: str) -> Any:
        """Return the raw agent instance."""
        info = self._agents.get(name)
        if info is None:
            raise KeyError(f"Agent '{name}' is not registered")
        return info.agent

    def list_agents(self) -> list[str]:
        """Return ordered list of registered agent names."""
        return list(self._pipeline_order)

    # ------------------------------------------------------------------
    # Event bus
    # ------------------------------------------------------------------

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        """Subscribe an async handler to an event."""
        self._event_handlers[event_name].append(handler)
        logger.debug("Subscribed handler to event '%s'", event_name)

    async def publish(self, event_name: str, data: dict) -> None:
        """Publish an event and invoke all subscribed handlers."""
        handlers = self._event_handlers.get(event_name, [])
        if not handlers:
            logger.debug("No handlers for event '%s'", event_name)
            return
        logger.debug("Publishing event '%s' to %d handler(s)", event_name, len(handlers))
        for handler in handlers:
            try:
                await handler(data)
            except Exception:
                logger.exception("Handler error for event '%s'", event_name)

    # ------------------------------------------------------------------
    # Single-agent execution
    # ------------------------------------------------------------------

    async def execute_agent(self, name: str, task: dict) -> dict:
        """Execute a single agent and return its output."""
        info = self._agents.get(name)
        if info is None:
            raise KeyError(f"Agent '{name}' is not registered")

        info.status = AgentStatus.RUNNING
        start = time.time()
        try:
            logger.info("Executing agent '%s'", name)
            result = await info.agent.execute(task)
            elapsed = time.time() - start
            info.status = AgentStatus.COMPLETED
            info.last_run = time.time()
            info.last_duration = elapsed
            info.last_error = None
            info.run_count += 1
            await self.publish(f"agent.{name}.completed", {"result": result})
            return result
        except Exception as exc:
            info.status = AgentStatus.ERROR
            info.last_error = str(exc)
            info.last_duration = time.time() - start
            logger.exception("Agent '%s' execution failed", name)
            await self.publish(f"agent.{name}.error", {"error": str(exc)})
            raise

    # ------------------------------------------------------------------
    # Pipeline execution
    # ------------------------------------------------------------------

    async def execute_pipeline(self, request: dict, agent_names: list[str] | None = None) -> PipelineRun:
        """
        Execute agents sequentially, threading output to the next stage.

        Parameters
        ----------
        request : dict
            The initial design request (theme, genre, etc.).
        agent_names : list[str] | None
            Specific agents to run. If None, runs all in registration order.
        """
        order = agent_names or list(self._pipeline_order)
        run_id = str(uuid.uuid4())
        run = PipelineRun(run_id=run_id, request=request)
        self._pipeline_runs[run_id] = run

        carry: dict = dict(request)

        for agent_name in order:
            stage = PipelineStage(agent_name=agent_name, input_data=dict(carry))
            run.stages.append(stage)

            if agent_name not in self._agents:
                stage.status = PipelineStageStatus.SKIPPED
                stage.error = f"Agent '{agent_name}' not registered"
                continue

            stage.status = PipelineStageStatus.RUNNING
            stage.started_at = time.time()
            try:
                output = await self.execute_agent(agent_name, carry)
                stage.output_data = output
                stage.status = PipelineStageStatus.COMPLETED
                carry.update(output)
            except Exception as exc:
                stage.status = PipelineStageStatus.ERROR
                stage.error = str(exc)
                run.status = "error"
                run.finished_at = time.time()
                await self.publish("pipeline.error", {"run_id": run_id, "stage": agent_name, "error": str(exc)})
                return run
            finally:
                stage.finished_at = time.time()

        run.status = "completed"
        run.finished_at = time.time()
        await self.publish("pipeline.completed", {"run_id": run_id})
        return run

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def get_status(self) -> dict:
        """Return a snapshot of kernel and agent statuses."""
        agents_status = {}
        for name, info in self._agents.items():
            agents_status[name] = {
                "status": info.status.value,
                "last_run": info.last_run,
                "last_duration_seconds": round(info.last_duration, 3) if info.last_duration is not None else None,
                "last_error": info.last_error,
                "run_count": info.run_count,
            }
        return {
            "kernel": "running",
            "registered_agents": len(self._agents),
            "agent_order": list(self._pipeline_order),
            "agents": agents_status,
            "pipeline_runs_total": len(self._pipeline_runs),
            "pipeline_runs": {
                rid: {
                    "status": run.status,
                    "stages": [
                        {
                            "agent": s.agent_name,
                            "status": s.status.value,
                        }
                        for s in run.stages
                    ],
                }
                for rid, run in list(self._pipeline_runs.items())[-10:]
            },
        }
