"""
🎯 VISUAL HOOKS TEMPLATE SYSTEM
===============================

Implements the Novatide Visual Hooks Image-Template Corpus.

Author: AI Assistant for Novatide Labs
"""

import yaml
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VisualTemplate:
    """Visual template with hook configuration."""
    id: str
    tone: str
    mood_tag: str
    tags: List[str]
    weight_default: float
    complexity_target: int
    revai_prompt: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VisualTemplate':
        """Create template from dictionary data."""
        return cls(
            id=data.get("id", ""),
            tone=data.get("tone", ""),
            mood_tag=data.get("mood_tag", ""),
            tags=data.get("tags", []),
            weight_default=data.get("weight_default", 1.0),
            complexity_target=data.get("complexity_target", 5),
            revai_prompt=data.get("revai_prompt", {})
        )


class VisualHooksSystem:
    """Main Visual Hooks Template System."""
    
    def __init__(self, templates_file: Path = Path("novatide_templates_simplified.yaml")):
        self.templates = self._load_templates(templates_file)
        print(f"🎯 Simplified Visual Hooks System initialized with {len(self.templates)} 2D templates")
    
    def _load_templates(self, templates_file: Path) -> Dict[str, VisualTemplate]:
        """Load visual templates from YAML file."""
        try:
            with open(templates_file, 'r') as f:
                data = yaml.safe_load(f)
            
            templates = {}
            for template_id, template_data in data.get("templates", {}).items():
                templates[template_id] = VisualTemplate.from_dict({
                    "id": template_id,
                    **template_data
                })
            return templates
        except Exception as e:
            print(f"⚠️ Error loading templates: {e}")
            return {}
    
    def select_template(self, story_analysis: Dict[str, Any]) -> Optional[VisualTemplate]:
        """Select optimal template based on story analysis."""
        if not self.templates:
            return None
        
        content_analysis = story_analysis.get("content_analysis", {})
        main_topic = content_analysis.get("main_topic", "").lower()
        
        # Score templates based on relevance
        template_scores = {}
        for template_id, template in self.templates.items():
            score = template.weight_default
            
            # Topic relevance scoring
            for tag in template.tags:
                if tag in main_topic:
                    score += 2.0
            
            template_scores[template_id] = score
        
        # Select best template
        if template_scores:
            best_template_id = max(template_scores, key=template_scores.get)
            return self.templates[best_template_id]
        
        return list(self.templates.values())[0] if self.templates else None
    
    def generate_enhanced_prompt(self, story_analysis: Dict[str, Any], 
                               insertion_point: Dict[str, Any]) -> Dict[str, Any]:
        """Generate enhanced prompt using Visual Hooks system."""
        
        template = self.select_template(story_analysis)
        if not template:
            return {"success": False, "error": "No suitable template found"}
        
        # Build enhanced prompt using template
        enhanced_prompt = self._build_template_prompt(template, story_analysis, insertion_point)
        
        return {
            "success": True,
            "enhanced_prompt": enhanced_prompt,
            "template_used": template.id,
            "template_tone": template.tone,
            "template_mood": template.mood_tag
        }
    
    def _build_template_prompt(self, template: VisualTemplate, 
                              story_analysis: Dict[str, Any], 
                              insertion_point: Dict[str, Any]) -> str:
        """Build simple 2D prompt from template specifications."""
        
        # Import banned words filter
        from domains.validation.banned_words_filter import filter_banned_words
        
        revai_prompt = template.revai_prompt
        context = revai_prompt.get("context", "Simple 2D news illustration")
        palette = revai_prompt.get("palette", ["#171717", "#F98404", "#F9B208", "#FFFFFF"])
        style = revai_prompt.get("style", "flat design editorial illustration")
        requirements = revai_prompt.get("requirements", [])
        
        # Extract key story elements
        content_analysis = story_analysis.get("content_analysis", {})
        key_terms = insertion_point.get("key_terms", [])
        story_focus = f"Story elements: {', '.join(key_terms[:2])}" if key_terms else "News content"
        
        # Build simple, clean prompt
        prompt_parts = [
            f"{context}.",
            f"Style: {style}.",
            f"Tone: {template.tone} and {template.mood_tag}.",
            "",
            "Colors:",
            f"- Navy background {palette[0]}",
            f"- Orange accents {palette[1]}",
            f"- White elements {palette[3]}",
            "",
            "Requirements:",
            *[f"- {req}" for req in requirements[:3]],  # Limit to top 3
            "",
            f"Content focus: {story_focus}",
            "",
            "Final style: Simple 2D news illustration with brand colors"
        ]
        
        initial_prompt = "\n".join(prompt_parts)
        
        # Filter banned words
        filtered_prompt, violations = filter_banned_words(initial_prompt)
        if violations:
            print(f"🚫 Filtered banned words from template: {violations}")
        
        # Ensure under 850 characters
        if len(filtered_prompt) > 850:
            filtered_prompt = filtered_prompt[:847] + "..."
        
        return filtered_prompt