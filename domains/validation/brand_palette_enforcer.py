"""
🎨 BRAND PALETTE ENFORCER
=========================

Lightweight agent that automatically ensures prompts contain correct brand colors
and flat design specifications.

Author: AI Assistant for Novatide Labs
"""

import re
from typing import Dict, Any, List


class BrandPaletteEnforcer:
    """Enforces brand palette and flat design requirements in prompts."""
    
    def __init__(self):
        """Initialize with Novatide brand specifications."""
        self.brand_colors = {
            "midnight_navy": "#0B1D4A",  # Primary dark background
            "novatide_orange": "#FF6C0D",  # Primary brand orange
            "selective_yellow": "#F9B208",  # Secondary gold/yellow
            "white": "#FFFFFF"  # White elements
        }
        
        # Novatide Official Brand Requirements
        self.required_elements = {
            "novatide_colors": "#171717,#F98404,#F9B208,#FFFFFF",  # Official Novatide palette
            "blueprint_style": "technical blueprint flat design",  # Required style
            "background": "dark charcoal background #171717",  # Mandatory background
            "grid_pattern": "blueprint grid pattern",  # Technical grid overlay
            "font": "Figtree font",  # Novatide font
            "negative_clause": "No photography, no 3D perspective, no gradients, no realistic textures"
        }
        
        # Ultra-strict 2D enforcement terms
        self.prohibited_3d_terms = [
            # 3D and depth terms - ZERO TOLERANCE
            (r'\b3D\b', 'completely flat 2D'),
            (r'\bthree.dimensional\b', 'flat 2D'),
            (r'\bdepth\b', 'flat surface'),
            (r'\bshadow(?:s|ed|ing)?\b', 'flat design'),
            (r'\bgradient(?:s)?\b', 'solid colors only'),
            (r'\bemboss(?:ed|ing)?\b', 'flat design'),
            (r'\bbevel(?:ed|ing)?\b', 'flat edges'),
            (r'\brelief\b', 'flat'),
            (r'\bperspective\b', 'flat view'),
            (r'\bvolume\b', 'flat shapes'),
            
            # Lighting and photorealistic terms
            (r'\blighting\b', 'flat colors'),
            (r'\bphotorealistic\b', 'flat 2D illustration'),
            (r'\bcinematic\b', 'editorial style'),
            (r'\bdramatic\b', 'clean'),
            (r'\batmospheric\b', 'clear'),
            (r'\blens flare\b', 'clean design'),
            (r'\breflection(?:s)?\b', 'flat surface'),
            
            # Complex visual effects - REMOVE ALL
            (r'\bparticle(?:s)?\b', 'simple shapes'),
            (r'\bglowing\b', 'bright color'),
            (r'\bsparkl(?:e|ing)\b', 'clean'),
            (r'\bshimmering\b', 'solid color'),
            (r'\bholographic\b', 'flat'),
            (r'\btexture(?:d|s)?\b', 'solid color'),
            
            # Text randomness prevention
            (r'\brandom text\b', 'relevant headline'),
            (r'\bplaceholder text\b', 'story title'),
            (r'\blorem ipsum\b', 'news headline'),
            
            # Futuristic/sci-fi terms 
            (r'\bfuturistic\b', 'modern'),
            (r'\bcyber(?:punk|space)?\b', 'digital'),
            (r'\bneon\b', 'bright'),
            (r'\bhologram\b', 'flat diagram'),
            (r'\bmatrix\b', 'grid'),
            (r'\bspaceship\b', 'simple icon'),
            (r'\bhyperspace\b', 'network')
        ]
        
    def enforce_brand_compliance(self, prompt: str) -> Dict[str, Any]:
        """
        Ensure brand compliance through conceptual improvements.
        
        Args:
            prompt: Original image prompt
            
        Returns:
            Dict with corrected prompt and enforcement details
        """
        original_prompt = prompt
        corrections_made = []
        
        # 1. Insert missing hex colors (strategic requirement)
        prompt, hex_corrections = self._ensure_hex_colors(prompt)
        corrections_made.extend(hex_corrections)
        
        # 2. Add "flat blueprint" descriptor if missing
        prompt, blueprint_corrections = self._ensure_flat_blueprint(prompt)
        corrections_made.extend(blueprint_corrections)
        
        # 3. SKIP prohibited terms replacement - causing incorrect negations
        # The template engine already handles style requirements properly
        # prohibited_corrections = []  # Disabled to prevent "no flat 2D" issues
        
        # 4. Ensure conceptual clarity
        prompt, clarity_corrections = self._enhance_conceptual_clarity(prompt)
        corrections_made.extend(clarity_corrections)
        
        # 5. Ensure under 850 character limit
        prompt, length_corrections = self._enforce_length_limit(prompt)
        corrections_made.extend(length_corrections)
        
        result = {
            "original_prompt": original_prompt,
            "corrected_prompt": prompt,
            "corrections_made": corrections_made,
            "character_count": len(prompt),
            "compliant": len(corrections_made) == 0 if len(original_prompt) == len(prompt) else True,
            "changes_summary": f"{len(corrections_made)} corrections applied"
        }
        
        if corrections_made:
            print(f"🎨 Brand enforcement applied: {len(corrections_made)} corrections")
            for correction in corrections_made:
                print(f"   • {correction}")
        else:
            print("✅ Prompt already brand compliant")
            
        return result
    
    def _ensure_hex_colors(self, prompt: str) -> tuple:
        """
        Novatide requirement: Ensure official color palette is present.
        Official colors: #171717,#F98404,#F9B208,#FFFFFF
        """
        import re
        corrections = []
        
        # Check for Novatide colors specifically
        novatide_colors = self.required_elements["novatide_colors"]
        has_novatide_palette = "#171717" in prompt and "#F98404" in prompt
        
        if not has_novatide_palette:
            # Add Novatide color specification
            if "color palette" in prompt:
                prompt = re.sub(r'color palette[^,]*', f'color palette {novatide_colors}', prompt)
                corrections.append("Updated to official Novatide color palette")
            else:
                prompt += f", official Novatide color palette {novatide_colors}"
                corrections.append("Added official Novatide color palette")
                
        return prompt, corrections
    
    def _ensure_flat_blueprint(self, prompt: str) -> tuple:
        """
        Novatide requirement: Add blueprint style elements if missing.
        """
        corrections = []
        
        # Check for blueprint style elements
        blueprint_style = self.required_elements["blueprint_style"]
        background = self.required_elements["background"]
        grid_pattern = self.required_elements["grid_pattern"]
        
        if "blueprint" not in prompt.lower():
            prompt += f", {blueprint_style}"
            corrections.append("Added Novatide blueprint style")
            
        if "#171717" not in prompt:
            prompt += f", {background}"
            corrections.append("Added mandatory dark charcoal background")
            
        if "grid pattern" not in prompt.lower():
            prompt += f", {grid_pattern}"
            corrections.append("Added blueprint grid pattern")
            
        return prompt, corrections
    
    def _enhance_color_concepts(self, prompt: str) -> tuple:
        """Enhance color concepts naturally without technical specifications."""
        corrections = []
        
        # Check if brand colors are conceptually present
        color_terms = ["navy", "blue", "orange", "golden", "yellow", "bright orange", "deep blue"]
        has_brand_colors = any(term in prompt.lower() for term in color_terms)
        
        if not has_brand_colors:
            # Add natural color description
            if "colors" in prompt.lower() or "palette" in prompt.lower():
                # Colors already mentioned, enhance them
                prompt = prompt.replace("colors", "navy blue and bright orange colors")
                corrections.append("Enhanced color description with brand colors")
            else:
                # Add subtle color guidance at the end
                prompt += " in navy blue and bright orange tones"
                corrections.append("Added natural brand color guidance")
        
        return prompt, corrections
    
    def _enhance_flat_concepts(self, prompt: str) -> tuple:
        """Enhance flat design concepts naturally."""
        corrections = []
        
        flat_terms = ["flat", "minimalist", "2d", "clean", "simple"]
        has_flat_style = any(term in prompt.lower() for term in flat_terms)
        
        if not has_flat_style:
            # Add natural flat design description
            if "style" in prompt.lower():
                prompt = prompt.replace("style", "flat minimalist style")
                corrections.append("Enhanced with flat design concept")
            else:
                prompt += " with clean minimalist approach"
                corrections.append("Added flat design guidance")
        
        # Ensure clarity concepts (not technical specifications)
        clarity_terms = ["clean", "clear", "simple", "minimal"]
        has_clarity = any(term in prompt.lower() for term in clarity_terms)
        
        if not has_clarity:
            prompt += " with clear composition"
            corrections.append("Added clarity concept")
        
        return prompt, corrections
    
    def _enhance_conceptual_clarity(self, prompt: str) -> tuple:
        """Enhance conceptual clarity without technical negatives."""
        corrections = []
        
        # Check for positive design concepts
        positive_terms = ["illustration", "graphic", "infographic", "editorial", "diagram"]
        has_positive_concept = any(term in prompt.lower() for term in positive_terms)
        
        if not has_positive_concept:
            # Add positive design concept
            prompt += " as editorial illustration"
            corrections.append("Added editorial illustration concept")
        
        # Ensure non-photographic approach is clear
        photo_avoiding_terms = ["illustration", "graphic", "diagram", "infographic"]
        avoids_photo = any(term in prompt.lower() for term in photo_avoiding_terms)
        
        if not avoids_photo:
            prompt += " in graphic illustration format"
            corrections.append("Clarified illustration format")
        
        return prompt, corrections
    
    def _replace_prohibited_terms(self, prompt: str) -> tuple:
        """Replace prohibited style terms with brand-compliant alternatives, but NOT in negative clauses."""
        import re
        corrections = []
        
        # Split prompt into parts to avoid replacing terms in negative clauses
        negative_patterns = [r'no\s+', r'not\s+', r'without\s+', r'avoiding\s+']
        
        # DO NOT replace terms in negative clauses (No, not, without, avoiding)
        # Only replace prohibited terms that appear as positive statements
        for pattern, replacement in self.prohibited_3d_terms:
            # Much safer approach: only replace if NOT in a negative context
            # Look for the pattern but check if it's preceded by negative words in a reasonable window
            matches = list(re.finditer(pattern, prompt, re.IGNORECASE))
            
            for match in reversed(matches):  # Go backwards to preserve indices
                start_pos = max(0, match.start() - 20)  # Look 20 chars back
                context_before = prompt[start_pos:match.start()].lower()
                
                # Skip if preceded by negative words
                if any(neg in context_before for neg in ['no ', 'not ', 'without ', 'avoiding ']):
                    continue
                    
                # Safe to replace this occurrence
                prompt = prompt[:match.start()] + replacement + prompt[match.end():]
                corrections.append(f"Replaced prohibited term with '{replacement}'")
        
        return prompt, corrections
    
    def _enforce_length_limit(self, prompt: str) -> tuple:
        """Ensure prompt stays under 850 character limit."""
        corrections = []
        
        if len(prompt) > 850:
            # Try to trim while preserving essential elements
            prompt = prompt[:847] + "..."
            corrections.append("Trimmed prompt to fit 850 character limit")
        
        return prompt, corrections
    
    def get_template_a(self, story_elements: List[str], visual_description: str) -> str:
        """
        Generate Template A: single-sentence content + compact style tag.
        
        Args:
            story_elements: Key story nouns and verbs
            visual_description: Brief visual concept
            
        Returns:
            Complete Template A prompt
        """
        # Build story context (limit to key elements)
        story_context = ", ".join(story_elements[:4])  # Top 4 elements
        
        # Template A structure
        template = f"{story_context}, {visual_description}. --palette {','.join(self.brand_colors.values())}; flat blueprint, ≥35% whitespace; --font Figtree heavy caps. No photo, no gradients, no 3D, no watermark."
        
        # Ensure under 850 chars
        if len(template) > 850:
            # Trim story context
            while len(template) > 850 and len(story_elements) > 1:
                story_elements = story_elements[:-1]
                story_context = ", ".join(story_elements)
                template = f"{story_context}, {visual_description}. --palette {','.join(self.brand_colors.values())}; flat blueprint, ≥35% whitespace; --font Figtree heavy caps. No photo, no gradients, no 3D, no watermark."
        
        return template
    
    def get_template_b(self, factual_context: str, visual_command: str) -> str:
        """
        Generate Template B: context line → visual line.
        
        Args:
            factual_context: Factual story context
            visual_command: Visual direction command
            
        Returns:
            Complete Template B prompt
        """
        footer = f" --palette {','.join(self.brand_colors.values())}; flat blueprint; --font Figtree. No photo, no gradients, no 3D."
        
        template = f"{factual_context}. {visual_command}.{footer}"
        
        # Ensure under 850 chars
        if len(template) > 850:
            # Trim factual context
            max_context_length = 850 - len(visual_command) - len(footer) - 4  # Account for punctuation
            if len(factual_context) > max_context_length:
                factual_context = factual_context[:max_context_length-3] + "..."
            template = f"{factual_context}. {visual_command}.{footer}"
        
        return template
    
    def get_template_c_fallback(self, subject: str, verb: str, object_: str, setting: str) -> str:
        """
        Generate Template C: structured slot-fill fallback.
        
        Args:
            subject: Main subject
            verb: Action verb  
            object_: Object of action
            setting: Setting/context
            
        Returns:
            Complete Template C prompt
        """
        palette = f"Palette: {','.join(self.brand_colors.values())}"
        style = "Style: flat blueprint"
        composition = "Composition: ≥35% whitespace, Figtree font"
        negative = "Negative: no photo, no gradients, no 3D, no watermark"
        
        template = f"{subject} {verb} {object_} {setting}. {palette}; {style}; {composition}; {negative}."
        
        return template[:850]  # Hard limit
    
    def validate_brand_compliance(self, prompt: str) -> Dict[str, Any]:
        """Check if prompt meets all brand requirements."""
        
        issues = []
        score = 100
        
        # Check for required colors
        missing_colors = []
        for color_name, hex_code in self.brand_colors.items():
            if hex_code not in prompt:
                missing_colors.append(f"{color_name} ({hex_code})")
        
        if missing_colors:
            issues.append(f"Missing brand colors: {', '.join(missing_colors)}")
            score -= 20
        
        # Check for flat style
        if "flat" not in prompt.lower() and "blueprint" not in prompt.lower():
            issues.append("Missing flat/blueprint style specification")
            score -= 15
        
        # Check for prohibited terms
        prohibited = ["3d", "photographic", "realistic", "gradient", "shadow"]
        found_prohibited = [term for term in prohibited if term in prompt.lower()]
        
        if found_prohibited:
            issues.append(f"Contains prohibited terms: {', '.join(found_prohibited)}")
            score -= 10 * len(found_prohibited)
        
        # Check length
        if len(prompt) > 850:
            issues.append(f"Exceeds 850 character limit ({len(prompt)} chars)")
            score -= 25
        
        return {
            "compliant": len(issues) == 0,
            "score": max(0, score),
            "issues": issues,
            "character_count": len(prompt)
        }


def enforce_brand_palette(prompt: str) -> Dict[str, Any]:
    """Convenience function for brand palette enforcement."""
    enforcer = BrandPaletteEnforcer()
    return enforcer.enforce_brand_compliance(prompt)