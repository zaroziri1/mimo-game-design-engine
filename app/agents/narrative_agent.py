"""
Narrative Agent — Storyline, dialogue, and branching paths.

Responsibilities:
  - Generate main storyline and side quests
  - Build dialogue trees with branching choices
  - Define character arcs and faction relationships
  - Create world lore and backstory
"""

from __future__ import annotations

import logging
from typing import Any

from app.kernel.agent_kernel import AgentKernel

logger = logging.getLogger(__name__)


class NarrativeAgent:
    """Generates narrative design including storylines, dialogue trees, and lore."""

    def __init__(self, kernel: AgentKernel) -> None:
        self.kernel = kernel
        self.name = "narrative"

    async def execute(self, task: dict) -> dict:
        """
        Produce narrative design documentation.

        Input keys:  concept, character_design
        Output keys: narrative_design
        """
        concept = task.get("concept", {})
        character_design = task.get("character_design", {})
        theme = concept.get("theme", task.get("theme", "fantasy"))
        genre = concept.get("genre", task.get("genre", "action-rpg"))

        logger.info("NarrativeAgent: generating narrative for %s %s", theme, genre)

        narrative = {
            "main_storyline": self._generate_main_story(theme, genre),
            "side_quests": self._generate_side_quests(theme),
            "dialogue_trees": self._generate_dialogue_trees(character_design, theme),
            "world_lore": self._generate_lore(theme),
            "faction_system": self._define_factions(theme),
            "branching_paths": self._define_branching_paths(),
        }

        await self.kernel.publish("narrative.generated", {"narrative_design": narrative})
        return {"narrative_design": narrative}

    def _generate_main_story(self, theme: str, genre: str) -> dict:
        return {
            "title": f"The {theme.title()} Reckoning",
            "logline": f"In a world shaped by {theme}, one unlikely hero must unite fractured factions to prevent an ancient threat from consuming reality itself.",
            "act_structure": [
                {
                    "act": 1,
                    "title": "The Awakening",
                    "summary": "Player discovers latent abilities and learns of the coming threat. Tutorial content integrated into narrative beats.",
                    "key_events": [
                        "Prologue: Inciting incident reveals the dormant threat",
                        "Player character origin — tied to theme-specific lore",
                        "First faction encounter — establishes political landscape",
                        "Act 1 climax: First direct confrontation with a harbinger",
                    ],
                },
                {
                    "act": 2,
                    "title": "The Gathering",
                    "summary": "Player travels across regions, assembling allies and uncovering the true scope of the threat. Major faction alliances and betrayals.",
                    "key_events": [
                        "Recruit core companions from each faction",
                        "Midpoint revelation: the threat has a human origin",
                        "Major betrayal — an ally defects to the antagonist",
                        "Act 2 climax: Failed assault forces a strategic retreat",
                    ],
                },
                {
                    "act": 3,
                    "title": "The Reckoning",
                    "summary": "Final preparations, resolution of companion arcs, and the climactic battle. Multiple endings based on player choices.",
                    "key_events": [
                        "Regroup and devise final strategy",
                        "Resolve the betrayer's arc (redemption or defeat)",
                        "Final dungeon with callbacks to earlier decisions",
                        "Ending branches: Sacrifice, Victory, or Transcendence",
                    ],
                },
            ],
            "total_estimated_narrative_words": 120000,
            "cinematic_count": 15,
            "voice_acted_lines_count": 3000,
        }

    def _generate_side_quests(self, theme: str) -> list[dict]:
        return [
            {
                "quest_id": "SQ-001",
                "title": "Echoes of the Past",
                "type": "lore",
                "description": "Investigate ancient ruins to uncover forgotten history",
                "reward": "Legendary lore item + companion backstory unlock",
                "estimated_time_minutes": 30,
            },
            {
                "quest_id": "SQ-002",
                "title": "The Merchant's Dilemma",
                "type": "moral_choice",
                "description": "Help or exploit a merchant caught between factions",
                "branches": ["aid_freely", "demand_payment", "report_to_authority"],
                "reward": "Varies by choice — unique vendor discount or faction standing",
                "estimated_time_minutes": 20,
            },
            {
                "quest_id": "SQ-003",
                "title": "Trial of the Champions",
                "type": "combat_challenge",
                "description": "Enter an arena tournament to prove strength",
                "reward": "Champion title + rare combat ability unlock",
                "estimated_time_minutes": 45,
            },
            {
                "quest_id": "SQ-004",
                "title": "Lost Signal",
                "type": "exploration",
                "description": "Track a mysterious signal to its source in uncharted territory",
                "reward": "New fast-travel point + secret area access",
                "estimated_time_minutes": 25,
            },
        ]

    def _generate_dialogue_trees(self, character_design: dict, theme: str) -> list[dict]:
        archetypes = character_design.get("archetypes", [])
        trees = []

        # Sample dialogue tree: first NPC encounter
        trees.append({
            "dialogue_id": "DLG-MAIN-001",
            "scene": "First meeting with the Elder",
            "npc": "Elder Voss",
            "nodes": [
                {
                    "node_id": "N1",
                    "speaker": "Elder Voss",
                    "text": "You carry a burden you do not yet understand. Tell me — why have you come?",
                    "responses": [
                        {"text": "I seek answers about the visions.", "next": "N2A", "alignment": "neutral"},
                        {"text": "I was told you could help me. So help.", "next": "N2B", "alignment": "aggressive"},
                        {"text": "I want to protect this place.", "next": "N2C", "alignment": "heroic"},
                    ],
                },
                {
                    "node_id": "N2A",
                    "speaker": "Elder Voss",
                    "text": "Visions? Then the resonance has chosen you. This is both a gift and a curse.",
                    "responses": [
                        {"text": "Explain the resonance.", "next": "N3", "alignment": "curious"},
                        {"text": "I do not believe in chosen ones.", "next": "N3", "alignment": "skeptical"},
                    ],
                },
                {
                    "node_id": "N2B",
                    "speaker": "Elder Voss",
                    "text": "Patience, outsider. Demands mean nothing in this place. But I see fire in you — that may prove useful.",
                    "responses": [
                        {"text": "I did not mean to offend.", "next": "N3", "alignment": "apologetic"},
                        {"text": "Then let the fire speak for itself.", "next": "N3", "alignment": "aggressive"},
                    ],
                },
                {
                    "node_id": "N2C",
                    "speaker": "Elder Voss",
                    "text": "Noble words. But protection requires sacrifice. Are you prepared for what that means?",
                    "responses": [
                        {"text": "I am.", "next": "N3", "alignment": "heroic"},
                        {"text": "I need to know more before I commit.", "next": "N3", "alignment": "cautious"},
                    ],
                },
                {
                    "node_id": "N3",
                    "speaker": "Elder Voss",
                    "text": "Very well. The path ahead will test everything you are. Take this — you will need it.",
                    "responses": [
                        {"text": "[Accept the item] Thank you.", "next": "END", "alignment": "grateful"},
                        {"text": "[Refuse] I rely on my own strength.", "next": "END", "alignment": "independent"},
                    ],
                },
            ],
            "alignment_impact": True,
        })

        return trees

    def _generate_lore(self, theme: str) -> dict:
        return {
            "creation_myth": f"In the age before memory, the {theme} force shaped the world from primordial chaos. "
                             "Three great powers emerged: the Builders, the Wanderers, and the Watchers.",
            "historical_eras": [
                {"era": "The Forging", "period": "0-500", "description": "World formation and first civilizations"},
                {"era": "The Convergence", "period": "500-1200", "description": "Factions unite under common threat, golden age begins"},
                {"era": "The Schism", "period": "1200-1800", "description": "Ideological fracture splits factions, wars erupt"},
                {"era": "The Silence", "period": "1800-present", "description": "An uneasy peace — the ancient threat stirs again"},
            ],
            "founding_legends": 12,
            "named_locations": 45,
            "notable_npcs": 30,
        }

    def _define_factions(self, theme: str) -> list[dict]:
        return [
            {
                "faction_id": "FAC-01",
                "name": "The Iron Covenant",
                "philosophy": "Strength through unity, order through discipline",
                "alignment": "lawful",
                "leader": "Commander Aldric",
                "standing_default": "neutral",
                "rewards_path": "Heavy armor, siege weapons, tactical abilities",
            },
            {
                "faction_id": "FAC-02",
                "name": "The Veil Walkers",
                "philosophy": "Knowledge is the ultimate power, secrets must be preserved",
                "alignment": "neutral",
                "leader": "Archon Seraphina",
                "standing_default": "wary",
                "rewards_path": "Stealth gear, information networks, illusion magic",
            },
            {
                "faction_id": "FAC-03",
                "name": "The Ember Collective",
                "philosophy": "Freedom above all — burn the old world to forge the new",
                "alignment": "chaotic",
                "leader": "Spark Kael",
                "standing_default": "hostile",
                "rewards_path": "Explosives, guerrilla tactics, fire-based abilities",
            },
        ]

    def _define_branching_paths(self) -> dict:
        return {
            "total_branch_points": 12,
            "major_decision_nodes": [
                {
                    "decision_id": "DEC-01",
                    "act": 1,
                    "description": "Choose which faction to assist first",
                    "options": 3,
                    "impact": "Determines mid-game alliance and available quests",
                },
                {
                    "decision_id": "DEC-02",
                    "act": 2,
                    "description": "Fate of the betrayer",
                    "options": 2,
                    "impact": "Alters final act companion roster and ending availability",
                },
                {
                    "decision_id": "DEC-03",
                    "act": 3,
                    "description": "The ultimate sacrifice",
                    "options": 3,
                    "impact": "Determines ending: Sacrifice, Victory, or Transcendence",
                },
            ],
            "ending_count": 3,
            "unique_scene_variations": 25,
        }
