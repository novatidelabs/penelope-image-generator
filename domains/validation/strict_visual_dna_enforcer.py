"""
🎨 STRICT VISUAL DNA ENFORCER
=============================

Sistema que genera prompts que REALMENTE cumplen con las reglas visuales
del Visual DNA Specification – AI Alpha document.

FUERZA CUMPLIMIENTO ESTRICTO de:
- Background #000000 obligatorio
- Solo colores oficiales: #000000, #ff6c0d, #f9b208, #ffffff  
- Estilo blueprint/técnico - NO fotografías
- Flat design vectorial - NO 3D, gradientes, sombras
- Aesthetic técnico profesional

Author: AI Assistant for Novatide Labs
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class StrictVisualDNATemplate:
    """Template que fuerza cumplimiento estricto del Visual DNA."""
    
    # COLORES OFICIALES ESTRICTOS
    OFFICIAL_COLORS = {
        "background": "#000000",      # Deep Black - OBLIGATORIO
        "primary": "#ff6c0d",        # Pumpkin Orange  
        "secondary": "#f9b208",      # Selective Yellow
        "text": "#ffffff"            # White - para texto
    }
    
    # ELEMENTOS ESTRICTAMENTE PROHIBIDOS
    FORBIDDEN_ELEMENTS = [
        "photography", "photorealistic", "realistic", "photo", "camera",
        "3d", "three-dimensional", "depth", "perspective", "3d render",
        "gradients", "gradient", "shadows", "drop shadow", "shadow",
        "glossy", "shiny", "reflective", "metallic", "glass",
        "texture", "textured", "rough", "smooth", "material",
        "lighting", "illuminated", "lit", "glowing", "bright light",
        "cartoon", "cartoonish", "anime", "comic", "illustration style",
        "artistic", "painterly", "brush strokes", "painted",
        "bokeh", "blur", "depth of field", "focus", "unfocused"
    ]
    
    # ELEMENTOS OBLIGATORIOS
    REQUIRED_ELEMENTS = [
        "flat design", "vector", "blueprint", "technical", "schematic",
        "orthographic", "engineering", "architectural", "diagram",
        "clean", "minimal", "geometric", "sharp", "precise"
    ]


class StrictVisualDNAEnforcer:
    """Enforcer que genera prompts 100% conformes con Visual DNA."""
    
    def __init__(self):
        self.template = StrictVisualDNATemplate()
        print("🎨 Strict Visual DNA Enforcer initialized")
        print("⚠️ ENFORCING STRICT COMPLIANCE WITH VISUAL DNA RULES")
    
    def generate_strict_visual_dna_prompt(self, content_description: str, theme: str = "bitcoin") -> str:
        """
        Genera prompt que FUERZA cumplimiento estricto con Visual DNA.
        
        NO acepta fotografías, 3D, gradientes, o elementos no conformes.
        SOLO genera flat design blueprint/técnico con colores oficiales.
        """
        
        # Base prompt que FUERZA las reglas visuales
        base_prompt = f"""STRICT NOVATIDE VISUAL DNA COMPLIANCE - NO DEVIATIONS ALLOWED

MANDATORY VISUAL REQUIREMENTS:
████████████████████████████████████████████████████████████

BACKGROUND (RULE 3.2):
- MUST BE: Solid #000000 (deep black) background ONLY
- NO other backgrounds allowed
- NO gradients, NO textures, NO patterns

COLOR PALETTE (RULE 3.1) - ONLY THESE COLORS:
- Background: #000000 (deep black)
- Primary accent: #ff6c0d (pumpkin orange)  
- Secondary accent: #f9b208 (selective yellow)
- Text/lines: #ffffff (white)
- NO OTHER COLORS PERMITTED

VISUAL STYLE (RULES 3.10-3.14) - MANDATORY:
- Flat design ONLY - completely flat, no depth
- Vector style - clean geometric shapes
- Blueprint aesthetic - technical/engineering style
- Orthographic projection - no perspective
- Thin white lines (2-4px) for outlines
- Sharp, precise geometric forms
- Schematic/diagram style - technical drawing

STRICTLY FORBIDDEN ELEMENTS:
- NO photography or photorealistic elements
- NO 3D rendering or depth effects  
- NO gradients or shadows of any kind
- NO lighting effects or glowing
- NO textures or materials
- NO perspective or vanishing points
- NO cartoon or artistic styles
- NO complex illustrations

CONTENT FOCUS: {content_description}
THEME ADAPTATION: {theme}

TECHNICAL SPECIFICATIONS:
- 16:9 aspect ratio
- Minimal whitespace (30% minimum)
- Maximum 3 icons/elements
- Grid overlay at 15% white opacity
- Clean alignment to geometric grid

GENERATE: Professional financial diagram in strict Novatide Visual DNA style
- Technical blueprint aesthetic ONLY
- Flat geometric shapes with white outlines
- Dark #000000 background mandatory
- Orange/yellow accents for data points
- White text labels minimal and clean
- Engineering/architectural drawing style
- NO deviations from these rules allowed"""

        # Verificar que no hay elementos prohibidos
        cleaned_prompt = self._remove_forbidden_elements(base_prompt)
        
        # Agregar enforcement adicional
        final_prompt = self._add_strict_enforcement(cleaned_prompt)
        
        return final_prompt
    
    def _remove_forbidden_elements(self, prompt: str) -> str:
        """Remueve cualquier elemento prohibido del prompt."""
        
        prompt_lower = prompt.lower()
        
        # Verificar elementos prohibidos
        for forbidden in self.template.FORBIDDEN_ELEMENTS:
            if forbidden in prompt_lower:
                # Reemplazar con elementos conformes
                replacements = {
                    "photography": "technical diagram",
                    "photorealistic": "blueprint schematic", 
                    "3d": "orthographic",
                    "gradient": "solid color",
                    "shadow": "clean outline",
                    "lighting": "uniform",
                    "cartoon": "technical"
                }
                
                replacement = replacements.get(forbidden, "flat design")
                prompt = re.sub(forbidden, replacement, prompt, flags=re.IGNORECASE)
        
        return prompt
    
    def _add_strict_enforcement(self, prompt: str) -> str:
        """Agrega enforcement estricto adicional."""
        
        enforcement = f"""

VISUAL DNA ENFORCEMENT - CRITICAL REQUIREMENTS:
████████████████████████████████████████████████

BACKGROUND ENFORCEMENT:
- MUST be solid #000000 (deep black) background
- If any other background detected: REJECT and regenerate
- NO exceptions to this rule

STYLE ENFORCEMENT:  
- MUST be flat design technical diagram ONLY
- If 3D, photographic, or realistic: REJECT immediately
- MUST look like engineering blueprint/schematic
- Vector art style with clean geometric shapes

COLOR ENFORCEMENT:
- ONLY colors allowed: #000000, #ff6c0d, #f9b208, #ffffff
- Any other colors detected: AUTOMATIC REJECTION
- Orange for primary elements, yellow for secondary
- White for text and outlines only

FINAL VALIDATION:
Generate a clean, professional Novatide financial diagram that follows these rules EXACTLY.
Must look like a technical blueprint or engineering schematic, NOT a photograph or 3D render."""

        return prompt + enforcement
    
    def validate_prompt_strict_compliance(self, prompt: str) -> Dict[str, Any]:
        """Valida cumplimiento estricto con Visual DNA."""
        
        violations = []
        compliance_score = 100
        
        prompt_lower = prompt.lower()
        
        # Verificar elementos prohibidos
        for forbidden in self.template.FORBIDDEN_ELEMENTS:
            if forbidden in prompt_lower:
                violations.append(f"Forbidden element detected: {forbidden}")
                compliance_score -= 10
        
        # Verificar elementos obligatorios
        required_found = 0
        for required in self.template.REQUIRED_ELEMENTS:
            if required in prompt_lower:
                required_found += 1
        
        if required_found < 3:
            violations.append("Insufficient required Visual DNA elements")
            compliance_score -= 20
        
        # Verificar colores oficiales mencionados
        colors_mentioned = sum(1 for color in self.template.OFFICIAL_COLORS.values() 
                             if color in prompt_lower)
        
        if colors_mentioned < 2:
            violations.append("Missing official color specifications")
            compliance_score -= 15
        
        # Verificar background obligatorio
        if "#000000" not in prompt and "black background" not in prompt_lower:
            violations.append("Missing mandatory #000000 background")
            compliance_score -= 25
        
        compliance_score = max(0, compliance_score)
        
        return {
            "compliance_score": compliance_score,
            "violations": violations,
            "is_strict_compliant": compliance_score >= 80,
            "enforcement_level": "STRICT_VISUAL_DNA",
            "background_check": "#000000" in prompt or "black background" in prompt_lower,
            "style_check": any(req in prompt_lower for req in ["flat", "blueprint", "technical", "diagram"]),
            "color_check": colors_mentioned >= 2
        }
    
    def create_theme_specific_prompt(self, theme: str, content: str) -> str:
        """Crea prompt específico del tema pero SIEMPRE conforme con Visual DNA."""
        
        theme_adaptations = {
            "bitcoin": {
                "elements": "network nodes, cryptographic patterns, digital vault",
                "primary_color": "#ff6c0d",
                "metaphor": "digital fortress architecture"
            },
            "ethereum": {
                "elements": "smart contract flow, gas efficiency, consensus mechanism", 
                "primary_color": "#f9b208",
                "metaphor": "virtual machine schematic"
            },
            "defi": {
                "elements": "protocol layers, liquidity flows, yield mechanisms",
                "primary_color": "#ff6c0d", 
                "metaphor": "financial engineering diagram"
            },
            "corporate": {
                "elements": "treasury allocation, balance sheets, risk metrics",
                "primary_color": "#f9b208",
                "metaphor": "corporate structure blueprint"
            }
        }
        
        adaptation = theme_adaptations.get(theme, theme_adaptations["bitcoin"])
        
        strict_prompt = f"""NOVATIDE VISUAL DNA - STRICT TECHNICAL DIAGRAM

MANDATORY SPECIFICATIONS:
- Background: Solid #000000 (deep black) ONLY
- Primary elements: {adaptation['primary_color']} (theme color)
- Supporting elements: #f9b208 or #ff6c0d
- Text/outlines: #ffffff (white)
- Style: Technical blueprint/schematic ONLY

CONTENT: {content}
THEME: {theme}
VISUAL METAPHOR: {adaptation['metaphor']}

ELEMENTS TO INCLUDE:
- {adaptation['elements']}
- Clean geometric shapes with white outlines
- Grid overlay at 15% opacity
- Minimal text labels in white
- Technical/engineering aesthetic

STRICT REQUIREMENTS:
- Flat design vector art ONLY
- NO photography, 3D, gradients, shadows
- Clean blueprint/schematic style
- Professional financial diagram
- Orthographic projection (no perspective)

Generate clean technical diagram following these rules EXACTLY."""

        return strict_prompt


if __name__ == "__main__":
    # Test del enforcer estricto
    enforcer = StrictVisualDNAEnforcer()
    
    test_prompt = enforcer.generate_strict_visual_dna_prompt(
        "Bitcoin adoption metrics", "bitcoin"
    )
    
    print("\\n🎨 STRICT VISUAL DNA PROMPT:")
    print("="*60)
    print(test_prompt)
    
    validation = enforcer.validate_prompt_strict_compliance(test_prompt)
    print(f"\\n📊 COMPLIANCE VALIDATION:")
    print(f"Score: {validation['compliance_score']}/100")
    print(f"Strict Compliant: {validation['is_strict_compliant']}")
    print(f"Violations: {len(validation['violations'])}")
    
    if validation['violations']:
        for violation in validation['violations']:
            print(f"  - {violation}")
