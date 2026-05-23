"""
Level Agent — Procedural level design and pacing.

Responsibilities:
  - Generate level layouts and structures
  - Define difficulty curves and pacing
  - Place encounters, rewards, and checkpoints
  - Balance exploration vs. progression
"""

from __future__ import annotations

import logging
import math
from typing import Any

from app.kernel.agent_kernel import AgentKernel

logger = logging.getLogger(__name__)


class LevelAgent:
    """Generates level designs, difficulty curves, and pacing schedules."""

    def __init__(self, kernel: AgentKernel) -> None:
        self.kernel = kernel
        self.name = "level"

    async def execute(self, task: dict) -> dict:
        """
        Produce level design documentation.

        Input keys:  concept, level_count (optional)
        Output keys: level_design
        """
        concept = task.get("concept", {})
        theme = concept.get("theme", task.get("theme", "fantasy"))
        genre = concept.get("genre", task.get("genre", "action-rpg"))
        level_count = task.get("level_count", 8)

        logger.info("LevelAgent: generating %d levels for %s %s", level_count, genre, theme)

        levels = [self._generate_level(i, level_count, theme, genre) for i in range(level_count)]
        difficulty_curve = self._build_difficulty_curve(level_count)
        pacing = self._design_pacing(levels)

        level_design = {
            "total_levels": level_count,
            "levels": levels,
            "difficulty_curve": difficulty_curve,
            "pacing_schedule": pacing,
            "progression_system": {
                "xp_per_level": [100 * (i + 1) for i in range(level_count)],
                "unlock_schedule": [f"Ability tier {i + 1}" for i in range(level_count)],
                "checkpoint_frequency": "Every major encounter",
            },
        }

        await self.kernel.publish("level.generated", {"level_design": level_design})
        return {"level_design": level_design}

    def _generate_level(self, index: int, total: int, theme: str, genre: str) -> dict:
        is_boss = (index + 1) % 3 == 0
        is_final = index == total - 1
        complexity = "tutorial" if index == 0 else ("climax" if is_final else "standard")

        level_types = ["dungeon", "overworld", "arena", "puzzle_chamber", "narrative_hub"]
        level_type = level_types[index % len(level_types)]

        return {
            "level_id": f"LVL-{index + 1:03d}",
            "name": f"{theme.title()} {level_type.replace('_', ' ').title()} {index + 1}",
            "type": level_type,
            "complexity": complexity,
            "estimated_playtime_minutes": 20 + (index * 5),
            "difficulty_rating": round(1 + (index / (total - 1)) * 9, 1) if total > 1 else 5.0,
            "has_boss": is_boss or is_final,
            "encounters": self._place_encounters(index, total, genre),
            "checkpoints": max(2, 2 + index),
            "rewards": self._generate_rewards(index, total),
            "environmental_hazards": self._generate_hazards(index, theme),
            "optional_objectives": [
                f"Hidden collectible in area {chr(65 + index % 4)}",
                f"Time trial challenge under {(60 - index * 3)} seconds",
            ],
        }

    def _place_encounters(self, index: int, total: int, genre: str) -> list[dict]:
        count = 3 + index
        encounter_types = ["combat", "puzzle", "exploration", "stealth", "boss"]
        encounters = []
        for i in range(count):
            etype = encounter_types[i % len(encounter_types)]
            if etype == "boss" and (index + 1) % 3 != 0:
                etype = "mini-boss"
            encounters.append({
                "encounter_id": f"ENC-{index}-{i}",
                "type": etype,
                "difficulty": round(1 + (index / max(total - 1, 1)) * 9, 1),
                "recommended_level": index + 1,
            })
        return encounters

    def _generate_rewards(self, index: int, total: int) -> list[dict]:
        rewards = [
            {"type": "currency", "amount": 100 * (index + 1)},
            {"type": "experience", "amount": 50 * (index + 1)},
        ]
        if (index + 1) % 3 == 0:
            rewards.append({"type": "rare_item", "name": f"Legendary Artifact {index + 1}"})
        if index == total - 1:
            rewards.append({"type": "achievement", "name": "Final Conqueror"})
        return rewards

    def _generate_hazards(self, index: int, theme: str) -> list[str]:
        base_hazards = ["spike_pits", "collapsing_platforms", "enemy_ambushes", "timed_doors"]
        theme_hazards = {
            "cyberpunk": ["electrified_floors", "turret_networks", "data_corruption_zones"],
            "fantasy": ["poison_clouds", "magical_wards", "cursed_ground"],
            "horror": ["darkness_zones", "sanity_drain", "jump_scare_triggers"],
        }
        hazards = list(base_hazards)
        hazards.extend(theme_hazards.get(theme, theme_hazards["fantasy"]))
        return hazards[: 3 + index]

    def _build_difficulty_curve(self, level_count: int) -> dict:
        points = []
        for i in range(level_count):
            # Sigmoid-like curve: slow start, steep middle, plateau near end
            x = (i / max(level_count - 1, 1)) * 12 - 6
            difficulty = 10 / (1 + math.exp(-x * 0.5))
            points.append({
                "level": i + 1,
                "difficulty": round(max(1.0, min(10.0, difficulty)), 2),
            })
        return {
            "curve_type": "sigmoid",
            "min_difficulty": 1.0,
            "max_difficulty": 10.0,
            "points": points,
        }

    def _design_pacing(self, levels: list[dict]) -> list[dict]:
        pacing = []
        for i, level in enumerate(levels):
            if level.get("has_boss"):
                segment = "climax"
            elif i == 0:
                segment = "introduction"
            elif i == len(levels) - 1:
                segment = "finale"
            elif i % 3 == 1:
                segment = "breather"
            else:
                segment = "escalation"

            pacing.append({
                "level": level["level_id"],
                "pacing_segment": segment,
                "intensity": "low" if segment in ("introduction", "breather") else "high" if segment in ("climax", "finale") else "medium",
                "recommended_break_after": segment in ("climax", "finale"),
            })
        return pacing
