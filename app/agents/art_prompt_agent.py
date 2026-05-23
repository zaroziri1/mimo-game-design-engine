"""
Art Prompt Agent — Art direction and visual design briefs.

Responsibilities:
  - Generate art direction briefs for each game area
  - Define visual style guides and color palettes
  - Produce AI art generation prompts
  - Create mood board descriptions
"""

from __future__ import annotations

import logging
from typing import Any

from app.kernel.agent_kernel import AgentKernel

logger = logging.getLogger(__name__)


class ArtPromptAgent:
    """Generates art direction documents, style guides, and AI art prompts."""

    def __init__(self, kernel: AgentKernel) -> None:
        self.kernel = kernel
        self.name = "art_prompt"

    async def execute(self, task: dict) -> dict:
        """
        Produce art direction documentation.

        Input keys:  concept, level_design, character_design
        Output keys: art_direction
        """
        concept = task.get("concept", {})
        level_design = task.get("level_design", {})
        character_design = task.get("character_design", {})
        theme = concept.get("theme", task.get("theme", "fantasy"))

        logger.info("ArtPromptAgent: generating art direction for %s", theme)

        art_direction = {
            "overall_style": self._define_overall_style(theme),
            "color_palettes": self._define_color_palettes(theme),
            "level_art_briefs": self._generate_level_briefs(level_design, theme),
            "character_art_briefs": self._generate_character_briefs(character_design, theme),
            "ui_style_guide": self._define_ui_style(theme),
            "mood_board": self._generate_mood_board(theme),
            "ai_prompts": self._generate_ai_prompts(theme),
        }

        await self.kernel.publish("art_direction.generated", {"art_direction": art_direction})
        return {"art_direction": art_direction}

    def _define_overall_style(self, theme: str) -> dict:
        styles = {
            "cyberpunk": {
                "primary_style": "Neo-noir cyberpunk",
                "references": ["Blade Runner", "Ghost in the Shell", "Cyberpunk 2077"],
                "rendering_style": "High-contrast with volumetric neon lighting",
                "texture_density": "High — dense urban surfaces with patina and wear",
                "camera_perspective": "Third-person over-the-shoulder with dynamic FOV",
            },
            "fantasy": {
                "primary_style": "High fantasy with painterly rendering",
                "references": ["The Witcher 3", "Elden Ring", "Baldur's Gate 3"],
                "rendering_style": "Warm golden-hour lighting with soft shadows",
                "texture_density": "Medium-high — natural surfaces with hand-painted detail",
                "camera_perspective": "Third-person with isometric option for exploration",
            },
            "horror": {
                "primary_style": "Dark atmospheric horror",
                "references": ["Silent Hill", "Dead Space", "Resident Evil Village"],
                "rendering_style": "Low-key lighting with heavy fog and particle effects",
                "texture_density": "High — decayed, damaged surfaces with visceral detail",
                "camera_perspective": "Over-the-shoulder with restricted view angles",
            },
        }
        return styles.get(theme, styles["fantasy"])

    def _define_color_palettes(self, theme: str) -> dict:
        palettes = {
            "cyberpunk": {
                "primary": ["#00f0ff", "#ff00aa", "#1a1a2e"],
                "secondary": ["#16213e", "#0f3460", "#e94560"],
                "accent": ["#00ff41", "#ffd700"],
                "mood": "Electric, high-contrast, neon-on-dark",
            },
            "fantasy": {
                "primary": ["#8B4513", "#228B22", "#DAA520"],
                "secondary": ["#4169E1", "#8B0000", "#2F4F4F"],
                "accent": ["#FFD700", "#C0C0C0"],
                "mood": "Warm, earthy with golden highlights",
            },
            "horror": {
                "primary": ["#1a1a1a", "#2d0a0a", "#333333"],
                "secondary": ["#4a0000", "#1a3a1a", "#0a0a2e"],
                "accent": ["#ff0000", "#00ff00"],
                "mood": "Oppressive, desaturated with shocking accent colors",
            },
        }
        return palettes.get(theme, palettes["fantasy"])

    def _generate_level_briefs(self, level_design: dict, theme: str) -> list[dict]:
        levels = level_design.get("levels", [])
        briefs = []
        for level in levels:
            briefs.append({
                "level_id": level.get("level_id", "LVL-000"),
                "level_name": level.get("name", "Unknown"),
                "art_brief": f"Create a {level.get('type', 'dungeon')} environment with {theme} aesthetic. "
                             f"Mood: {'intense' if level.get('has_boss') else 'exploratory'}. "
                             f"Estimated playtime: {level.get('estimated_playtime_minutes', 30)} minutes — "
                             f"visual variety must sustain interest.",
                "key_visual_elements": [
                    f"Signature {theme} landmark as focal point",
                    "Environmental storytelling through prop placement",
                    "Lighting transition to guide player pathing",
                    "3-4 distinct sub-areas within the level",
                ],
                "reference_images_needed": [
                    "Wide establishing shot",
                    "Key gameplay arena",
                    "Environmental detail close-ups",
                    "Lighting mood reference",
                ],
            })
        return briefs

    def _generate_character_briefs(self, character_design: dict, theme: str) -> list[dict]:
        archetypes = character_design.get("archetypes", [])
        briefs = []
        for arch in archetypes:
            briefs.append({
                "character_name": arch.get("name", "Unknown"),
                "role": arch.get("role", "Unknown"),
                "art_brief": f"Design a {arch['role']} character for a {theme} setting. "
                             f"Silhouette must be instantly recognizable. "
                             f"Color coding: use the {arch['role'].lower()} role color from the style guide.",
                "required_turnaround_views": ["front", "3/4", "back", "profile"],
                "expression_sheet": ["neutral", "combat", "victory", "defeat"],
                "equipment_variants": 3,
                "color_variants": ["default", "elite", "legendary"],
            })
        return briefs

    def _define_ui_style(self, theme: str) -> dict:
        return {
            "font_primary": "Custom geometric sans-serif",
            "font_secondary": "Serif for lore and dialogue",
            "hud_style": "Minimal diegetic — health and abilities integrated into character model",
            "menu_transitions": "Smooth 3D parallax with ambient audio",
            "icon_style": "Flat with subtle gradients, 64x64 base resolution",
            "tooltip_behavior": "Contextual, appears on hover with 0.3s delay",
            "color_scheme": "Dark background with accent colors from primary palette",
            "accessibility": "Colorblind modes, scalable UI, high-contrast option",
        }

    def _generate_mood_board(self, theme: str) -> dict:
        return {
            "title": f"{theme.title()} Visual Identity Mood Board",
            "categories": [
                {
                    "name": "Environment",
                    "description": f"Key {theme} locations that define the visual language",
                    "image_count": 8,
                },
                {
                    "name": "Characters",
                    "description": "Archetype-defining character concepts",
                    "image_count": 6,
                },
                {
                    "name": "Props and Items",
                    "description": "Signature weapons, tools, and artifacts",
                    "image_count": 10,
                },
                {
                    "name": "Lighting and Atmosphere",
                    "description": "Time-of-day and weather mood references",
                    "image_count": 5,
                },
            ],
            "total_reference_images": 29,
        }

    def _generate_ai_prompts(self, theme: str) -> list[dict]:
        return [
            {
                "prompt_id": "PROMPT-ENV-001",
                "category": "environment",
                "prompt": f"Concept art of a vast {theme} cityscape at dusk, neon signs reflecting on wet streets, "
                          f"dense architecture with layered verticality, atmospheric fog, "
                          f"dramatic lighting, painterly style, 4K detail",
                "negative_prompt": "cartoon, anime, low quality, blurry",
                "recommended_model": "Stable Diffusion XL",
                "aspect_ratio": "16:9",
            },
            {
                "prompt_id": "PROMPT-CHAR-001",
                "category": "character",
                "prompt": f"Full-body character concept art of a warrior in {theme} styled armor, "
                          f"dynamic pose, detailed weapon design, dramatic rim lighting, "
                          f"clean background, professional game art style",
                "negative_prompt": "deformed, blurry, low detail, text",
                "recommended_model": "Stable Diffusion XL",
                "aspect_ratio": "3:4",
            },
            {
                "prompt_id": "PROMPT-PROP-001",
                "category": "prop",
                "prompt": f"Close-up product shot of a {theme} legendary weapon, intricate engravings, "
                          f"glowing energy effects, dark background, studio lighting, "
                          f"photorealistic rendering",
                "negative_prompt": "blurry, cartoon, low resolution",
                "recommended_model": "Stable Diffusion XL",
                "aspect_ratio": "1:1",
            },
        ]
