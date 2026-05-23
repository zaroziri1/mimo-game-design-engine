"""
Character Agent — Character design, stats, and balance.

Responsibilities:
  - Generate character archetypes and classes
  - Define base stats, abilities, and progression
  - Run balance simulations
  - Produce stat curves and ability trees
"""

from __future__ import annotations

import logging
from typing import Any

from app.kernel.agent_kernel import AgentKernel

logger = logging.getLogger(__name__)


class CharacterAgent:
    """Generates character designs, stat blocks, and balance analysis."""

    def __init__(self, kernel: AgentKernel) -> None:
        self.kernel = kernel
        self.name = "character"

    async def execute(self, task: dict) -> dict:
        """
        Produce character design documentation.

        Input keys:  concept, character_count (optional)
        Output keys: character_design
        """
        concept = task.get("concept", {})
        theme = concept.get("theme", task.get("theme", "fantasy"))
        genre = concept.get("genre", task.get("genre", "action-rpg"))
        count = task.get("character_count", 4)

        logger.info("CharacterAgent: generating %d characters for %s", count, theme)

        archetypes = self._generate_archetypes(count, theme, genre)
        balance_report = self._run_balance_analysis(archetypes)

        character_design = {
            "archetypes": archetypes,
            "stat_system": self._define_stat_system(),
            "ability_framework": self._define_ability_framework(),
            "progression_model": self._define_progression(),
            "balance_report": balance_report,
        }

        await self.kernel.publish("character.generated", {"character_design": character_design})
        return {"character_design": character_design}

    def _generate_archetypes(self, count: int, theme: str, genre: str) -> list[dict]:
        templates = [
            {
                "name": "Vanguard",
                "role": "Tank",
                "description": "Frontline defender with high durability and crowd control",
                "base_stats": {"health": 150, "attack": 60, "defense": 120, "speed": 40, "magic": 30},
                "abilities": [
                    {"name": "Shield Wall", "type": "defensive", "cooldown": 12, "description": "Absorbs 80% incoming damage for 5 seconds"},
                    {"name": "Taunt", "type": "control", "cooldown": 15, "description": "Forces all nearby enemies to target the Vanguard"},
                    {"name": "Fortress Stance", "type": "ultimate", "cooldown": 60, "description": "Immobilizes but grants 50% damage reduction and reflects attacks"},
                ],
            },
            {
                "name": "Striker",
                "role": "DPS",
                "description": "High burst damage dealer with combo chains",
                "base_stats": {"health": 90, "attack": 140, "defense": 50, "speed": 100, "magic": 40},
                "abilities": [
                    {"name": "Blade Flurry", "type": "offensive", "cooldown": 8, "description": "5-hit combo dealing escalating damage"},
                    {"name": "Evasive Strike", "type": "mobility", "cooldown": 10, "description": "Dash through enemies dealing damage"},
                    {"name": "Execution", "type": "ultimate", "cooldown": 45, "description": "Single massive hit — bonus damage below 30% HP targets"},
                ],
            },
            {
                "name": "Arcanist",
                "role": "Caster",
                "description": "Area-of-effect magic damage with crowd control",
                "base_stats": {"health": 80, "attack": 50, "defense": 40, "speed": 60, "magic": 150},
                "abilities": [
                    {"name": "Fireball", "type": "offensive", "cooldown": 6, "description": "Projectile that explodes on impact"},
                    {"name": "Frost Nova", "type": "control", "cooldown": 18, "description": "Freezes all enemies in radius for 3 seconds"},
                    {"name": "Meteor Storm", "type": "ultimate", "cooldown": 90, "description": "Rain of meteors over a large area"},
                ],
            },
            {
                "name": "Phantom",
                "role": "Assassin",
                "description": "Stealth-based single-target elimination specialist",
                "base_stats": {"health": 70, "attack": 130, "defense": 35, "speed": 130, "magic": 60},
                "abilities": [
                    {"name": "Shadow Step", "type": "mobility", "cooldown": 10, "description": "Teleport behind target and gain brief stealth"},
                    {"name": "Poison Blade", "type": "offensive", "cooldown": 7, "description": "Applies stacking poison damage over time"},
                    {"name": "Death Mark", "type": "ultimate", "cooldown": 60, "description": "Marks target — all damage amplified 50% for 8 seconds"},
                ],
            },
        ]
        return templates[:count]

    def _define_stat_system(self) -> dict:
        return {
            "primary_stats": ["health", "attack", "defense", "speed", "magic"],
            "derived_stats": {
                "dodge_chance": "speed / 200",
                "critical_rate": "attack / 300",
                "spell_power": "magic * 1.5",
                "armor_reduction": "defense / 100",
            },
            "stat_caps": {
                "health": 999,
                "attack": 250,
                "defense": 200,
                "speed": 200,
                "magic": 250,
            },
            "growth_per_level": {
                "health": 12,
                "attack": 3,
                "defense": 2,
                "speed": 1,
                "magic": 3,
            },
        }

    def _define_ability_framework(self) -> dict:
        return {
            "ability_slots": 4,
            "ability_types": ["offensive", "defensive", "mobility", "control", "ultimate"],
            "cooldown_categories": {
                "basic": "0-8 seconds",
                "advanced": "8-20 seconds",
                "ultimate": "45-90 seconds",
            },
            "ability_scaling": "Linear with corresponding primary stat",
            "combo_system": "Chain abilities within 3-second windows for bonus effects",
        }

    def _define_progression(self) -> dict:
        return {
            "max_level": 50,
            "xp_curve": "exponential (base 100, multiplier 1.15 per level)",
            "skill_points_per_level": 2,
            "ability_unlock_levels": [1, 5, 10, 15, 20, 30],
            "prestige_system": "Post-50 prestige ranks with cosmetic rewards",
        }

    def _run_balance_analysis(self, archetypes: list[dict]) -> dict:
        if not archetypes:
            return {"status": "no_data"}

        total_power = []
        for arch in archetypes:
            stats = arch["base_stats"]
            power = stats["attack"] + stats["defense"] + stats["speed"] + stats["magic"]
            total_power.append({"name": arch["name"], "total_power": power})

        powers = [p["total_power"] for p in total_power]
        avg_power = sum(powers) / len(powers)
        max_deviation = max(abs(p - avg_power) for p in powers)

        return {
            "power_scores": total_power,
            "average_power": round(avg_power, 1),
            "max_deviation_percent": round((max_deviation / avg_power) * 100, 1) if avg_power > 0 else 0,
            "balance_status": "PASS" if max_deviation / avg_power < 0.25 else "NEEDS_ADJUSTMENT",
            "recommendations": [
                "Striker and Phantom have high offensive stats — verify DPS output in playtesting",
                "Vanguard HP pool may need tuning for endgame content",
                "Consider adding utility abilities to differentiate roles further",
            ],
        }
