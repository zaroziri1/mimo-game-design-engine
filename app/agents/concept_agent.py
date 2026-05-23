"""
Concept Agent — Generates core game concepts.

Responsibilities:
  - Define core game mechanics
  - Establish theme and setting
  - Analyze target audience and market fit
  - Produce a high-level design pitch
"""

from __future__ import annotations

import logging
from typing import Any

from app.kernel.agent_kernel import AgentKernel

logger = logging.getLogger(__name__)


class ConceptAgent:
    """Generates foundational game concepts based on input parameters."""

    def __init__(self, kernel: AgentKernel) -> None:
        self.kernel = kernel
        self.name = "concept"

    async def execute(self, task: dict) -> dict:
        """
        Produce a game concept document.

        Input keys:  theme, genre, target_platform, constraints
        Output keys: concept
        """
        theme = task.get("theme", "fantasy")
        genre = task.get("genre", "action-rpg")
        platform = task.get("target_platform", "pc")
        constraints = task.get("constraints", [])

        logger.info("ConceptAgent: generating concept for %s %s on %s", genre, theme, platform)

        concept = {
            "game_title": f"Project {theme.title()}",
            "theme": theme,
            "genre": genre,
            "target_platform": platform,
            "core_mechanics": self._generate_mechanics(genre, theme),
            "target_audience": self._analyze_audience(genre, theme),
            "unique_selling_points": self._generate_usps(genre, theme),
            "design_pillars": [
                "Player agency in every decision",
                "Meaningful progression systems",
                "Accessible depth — easy to learn, hard to master",
            ],
            "constraints": constraints,
            "estimated_scope": self._estimate_scope(genre, platform),
        }

        await self.kernel.publish("concept.generated", {"concept": concept})
        return {"concept": concept}

    def _generate_mechanics(self, genre: str, theme: str) -> list[dict]:
        mechanics_db = {
            "action-rpg": [
                {"name": "Real-time combat", "description": "Combo-based melee and ranged combat with dodge mechanics"},
                {"name": "Skill trees", "description": "Branching ability trees tied to playstyle archetypes"},
                {"name": "Loot system", "description": "Procedurally generated gear with rarity tiers"},
                {"name": "Crafting", "description": "Resource gathering and item crafting at workbenches"},
            ],
            "strategy": [
                {"name": "Turn-based tactics", "description": "Grid-based movement with action point economy"},
                {"name": "Resource management", "description": "Gather, allocate, and spend across multiple resource types"},
                {"name": "Tech tree", "description": "Research unlocks and civilization progression"},
            ],
            "puzzle": [
                {"name": "Physics puzzles", "description": "Object manipulation to solve spatial challenges"},
                {"name": "Pattern matching", "description": "Color, shape, and sequence-based puzzle mechanics"},
            ],
        }
        base_mechanics = mechanics_db.get(genre, mechanics_db["action-rpg"])
        # Append theme-specific flavor
        base_mechanics.append({
            "name": f"{theme.title()} integration",
            "description": f"Core systems themed around {theme} aesthetic and lore",
        })
        return base_mechanics

    def _analyze_audience(self, genre: str, theme: str) -> dict:
        return {
            "primary_demographic": "18-34",
            "secondary_demographic": "14-18",
            "player_types": ["Achievers", "Explorers"],
            "experience_level": "Intermediate",
            "session_length_target": "30-60 minutes",
            "market_segment": f"{theme} {genre} enthusiasts",
            "competitors": [f"{theme.title()} Legends", f"The {genre.replace('-', ' ').title()}"],
            "market_fit_score": 0.78,
        }

    def _generate_usps(self, genre: str, theme: str) -> list[str]:
        return [
            f"Unique {theme}-infused world with handcrafted lore",
            f"Genre-defining {genre} mechanics with modern polish",
            "Seamless single-player and cooperative modes",
            "Procedural content ensures high replayability",
        ]

    def _estimate_scope(self, genre: str, platform: str) -> dict:
        return {
            "team_size": "8-15",
            "development_months": "18-24",
            "content_volume": "40+ hours core content",
            "target_rating": "T (Teen)",
        }
