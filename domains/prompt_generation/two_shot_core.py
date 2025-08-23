#!/usr/bin/env python3
"""
🎬 TWO-SHOT PROMPTING CORE
==========================

Implementación core del método Two-Shot Prompting basado en
"Mastering the Two-Shot Prompting Method for GPT-Image 1"

Author: AI Assistant for Novatide Labs
"""

import asyncio
import time
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

from agents.observability_logger import ObservabilityLoggerAgent


class PromptShotType(Enum):
    """Tipos de shots en el método Two-Shot."""
    INITIAL = "initial"      # Shot 1: Concepto creativo
    REFINEMENT = "refinement"  # Shot 2: Brand compliance


class VisualDNAElement(Enum):
    """Elementos del Visual DNA de Novatide (no cinematográficos)."""
    BLUEPRINT_AESTHETIC = "blueprint_aesthetic"
    GRID_POSITIONING = "grid_positioning"
    ICON_METAPHORS = "icon_metaphors"
    FLOW_DIAGRAMS = "flow_diagrams"
    DATA_VISUALIZATION = "data_visualization"
    MINIMAL_COMPOSITION = "minimal_composition"
    TECHNICAL_PRECISION = "technical_precision"
    NONE = "none"


@dataclass
class PromptShot:
    """Representa un shot individual en el proceso."""
    shot_type: PromptShotType
    prompt_text: str
    timestamp: datetime = field(default_factory=datetime.now)
    tokens_used: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TwoShotResult:
    """Resultado del proceso Two-Shot."""
    success: bool
    initial_shot: Optional[PromptShot] = None
    refinement_shot: Optional[PromptShot] = None
    total_processing_time: float = 0.0
    brand_compliance_score: float = 0.0
    visual_dna_quality_score: float = 0.0
    final_prompt: str = ""
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TwoShotRequest:
    """Request para el proceso Two-Shot."""
    story_content: str
    analysis_data: Dict[str, Any]
    visual_dna_element: Optional[VisualDNAElement] = None
    content_type: str = "conceptual"
    tone: str = "authoritative"


class BrandProfileEngine:
    """Motor de perfiles de marca según el documento."""
    
    def __init__(self, logger: ObservabilityLoggerAgent):
        self.logger = logger
        
    def load_brand_profile(self) -> Dict[str, Any]:
        """Carga perfil Novatide basado en Visual DNA."""
        return {
            "brandName": "Novatide",
            "colors": {
                "primary": "#ff6c0d",  # Pumpkin Orange
                "secondary": ["#000000", "#f9b208", "#ffffff"]
            },
            "styleDescriptors": [
                "blueprint aesthetic",
                "flat design illustration",
                "orthographic projection", 
                "high-impact metaphor",
                "minimalist",
                "geometric"
            ],
            "toneDescriptors": [
                "authoritative",
                "analytical",
                "professional",
                "sophisticated"
            ],
            "forbiddenContent": [
                "photography",
                "photorealistic rendering",
                "3D perspective",
                "vanishing point effects",
                "gradients",
                "drop shadows",
                "beveled edges",
                "cartoonish style",
                "cluttered compositions",
                "dynamic motion",
                "cinematic effects"
            ],
            "requiredElements": [
                "deep black background #000000",
                "brand color accent #ff6c0d",
                "16:9 aspect ratio",
                "φ-grid positioning",
                "minimum 30% whitespace",
                "blueprint grid overlay",
                "Figtree typography",
                "flat design illustration"
            ],
            "technicalConstraints": {
                "maxPromptLength": 850,
                "aspectRatio": "16:9"
            }
        }
    
    def validate_prompt(self, prompt: str, profile: Dict[str, Any]) -> List[str]:
        """Valida prompt contra perfil de marca."""
        issues = []
        
        # Verificar contenido prohibido
        for forbidden in profile.get("forbiddenContent", []):
            if re.search(rf"\b{re.escape(forbidden)}\b", prompt, re.IGNORECASE):
                issues.append(f"Contains forbidden: '{forbidden}'")
        
        # Verificar longitud
        max_length = profile.get("technicalConstraints", {}).get("maxPromptLength", 850)
        if len(prompt) > max_length:
            issues.append(f"Too long: {len(prompt)} chars (max: {max_length})")
            
        return issues
    
    def apply_brand_to_prompt(self, base_prompt: str, profile: Dict[str, Any], 
                             shot_type: PromptShotType) -> str:
        """Aplica perfil de marca al prompt."""
        branded_prompt = base_prompt
        
        if shot_type == PromptShotType.REFINEMENT:
            # Solo en refinement aplicamos brand compliance completo
            primary_color = profile.get("colors", {}).get("primary", "#ff6c0d")
            branded_prompt += f", using {profile['brandName']} brand colors with {primary_color} accent"
            
            # Agregar descriptores de estilo clave
            styles = profile.get("styleDescriptors", [])[:3]  # Máximo 3
            if styles:
                style_text = ", ".join(styles)
                branded_prompt += f", in {style_text} style"
            
            # Elementos requeridos críticos
            branded_prompt += ", deep black background #000000"
            branded_prompt += ", 16:9 aspect ratio"
            branded_prompt += ", blueprint aesthetic with orthographic projection"
            
        return branded_prompt


class VisualDNAEngine:
    """Motor de elementos Visual DNA de Novatide (no cinematográficos)."""
    
    def __init__(self):
        self.elements = {
            VisualDNAElement.BLUEPRINT_AESTHETIC: {
                "components": [
                    "2D editorial illustration inspired by Saul Bass",
                    "minimalist and abstract design with dramatic tension",
                    "flat geometric shapes with bold outlines",
                    "high contrast cinematic composition"
                ],
                "refinement": "apply Novatide Visual DNA v2.0 refinements while preserving Saul Bass-inspired minimalism and abstract editorial style"
            },
            VisualDNAElement.GRID_POSITIONING: {
                "components": [
                    "φ-grid (Golden Ratio) positioning",
                    "balanced composition",
                    "aligned elements",
                    "structured layout"
                ],
                "refinement": "adjust positioning to φ-grid, ensure visual balance"
            },
            VisualDNAElement.ICON_METAPHORS: {
                "components": [
                    "powerful visual metaphors with dramatic symbolism",
                    "abstract concept visualization",
                    "minimalist symbolic representation",
                    "cinematic storytelling elements"
                ],
                "refinement": "simplify metaphors to essential forms, ensure dramatic visual impact"
            },
            VisualDNAElement.FLOW_DIAGRAMS: {
                "components": [
                    "clean arrow-based flows",
                    "process visualization",
                    "logical connections",
                    "step-by-step clarity"
                ],
                "refinement": "simplify flow paths, ensure logical progression"
            },
            VisualDNAElement.DATA_VISUALIZATION: {
                "components": [
                    "abstract data storytelling with dramatic elements",
                    "minimalist infographic style with bold shapes",
                    "clear metrics focus with cinematic tension",
                    "no decorative elements"
                ],
                "refinement": "remove chart clutter, focus on key data"
            },
            VisualDNAElement.MINIMAL_COMPOSITION: {
                "components": [
                    "30% minimum whitespace",
                    "single focal point",
                    "uncluttered design",
                    "essential elements only"
                ],
                "refinement": "increase whitespace, remove non-essential elements"
            },
            VisualDNAElement.TECHNICAL_PRECISION: {
                "components": [
                    "consistent element sizing",
                    "uniform visual treatment",
                    "precise alignment",
                    "professional finish"
                ],
                "refinement": "ensure consistent styling, perfect alignment"
            }
        }
    
    def apply_element(self, base_prompt: str, element: VisualDNAElement) -> str:
        """Aplica elemento de Visual DNA al prompt inicial."""
        if element == VisualDNAElement.NONE or element not in self.elements:
            return base_prompt
            
        element_data = self.elements[element]
        components = element_data["components"][:3]  # Máximo 3 componentes
        
        enhanced_prompt = base_prompt
        for component in components:
            enhanced_prompt += f", {component}"
            
        return enhanced_prompt
    
    def get_refinement_guidance(self, element: VisualDNAElement) -> str:
        """Obtiene guía de refinamiento para el elemento."""
        if element == VisualDNAElement.NONE or element not in self.elements:
            return ""
        return self.elements[element].get("refinement", "")


class TwoShotPromptingEngine:
    """Motor principal del Two-Shot Prompting Method."""
    
    def __init__(self, config: Dict[str, Any], logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.brand_engine = BrandProfileEngine(logger)
        self.visual_dna_engine = VisualDNAEngine()
        
    async def process_two_shot(self, request: TwoShotRequest) -> TwoShotResult:
        """
        Proceso principal Two-Shot para Visual DNA:
        1. Shot 1: Concepto creativo con elementos Visual DNA
        2. Shot 2: Refinamiento con brand compliance completo
        """
        start_time = time.time()
        
        try:
            self.logger.log_agent_interaction("TwoShotPrompting", "Starting Two-Shot process", "", "start")
            
            # Cargar perfil de marca
            brand_profile = self.brand_engine.load_brand_profile()
            
            # SHOT 1: Initial Creative Prompt
            initial_shot = await self._create_initial_shot(request, brand_profile)
            if not initial_shot:
                return TwoShotResult(
                    success=False,
                    error_message="Failed to create initial shot",
                    total_processing_time=time.time() - start_time
                )
            
            # SHOT 2: Refinement Prompt
            refinement_shot = await self._create_refinement_shot(
                initial_shot, request, brand_profile
            )
            if not refinement_shot:
                return TwoShotResult(
                    success=False,
                    initial_shot=initial_shot,
                    error_message="Failed to create refinement shot",
                    total_processing_time=time.time() - start_time
                )
            
            # Calcular scores de calidad
            compliance_score = self._calculate_brand_compliance(
                refinement_shot.prompt_text, brand_profile
            )
            
            visual_dna_score = self._calculate_visual_dna_quality(
                initial_shot.prompt_text, request.visual_dna_element
            )
            
            processing_time = time.time() - start_time
            
            result = TwoShotResult(
                success=True,
                initial_shot=initial_shot,
                refinement_shot=refinement_shot,
                total_processing_time=processing_time,
                brand_compliance_score=compliance_score,
                visual_dna_quality_score=visual_dna_score,
                final_prompt=refinement_shot.prompt_text,
                metadata={
                    "visual_dna_element": request.visual_dna_element.value if request.visual_dna_element else "none",
                    "content_type": request.content_type
                }
            )
            
            self.logger.log_agent_interaction(
                "TwoShotPrompting",
                f"Two-Shot completed successfully",
                f"Compliance: {compliance_score:.1f}%, Time: {processing_time:.2f}s",
                "success"
            )
            
            return result
            
        except Exception as e:
            processing_time = time.time() - start_time
            error_msg = f"Two-Shot process failed: {str(e)}"
            
            self.logger.log_error("TwoShotPrompting", error_msg, "", "error")
            
            return TwoShotResult(
                success=False,
                error_message=error_msg,
                total_processing_time=processing_time
            )
    
    async def _create_initial_shot(self, request: TwoShotRequest, 
                                 brand_profile: Dict[str, Any]) -> Optional[PromptShot]:
        """
        Shot 1: Prompt creativo inicial.
        Enfoque en concepto y elementos Visual DNA.
        """
        try:
            # Extraer elementos de la historia
            story_summary = request.analysis_data.get("summary", "")
            key_themes = request.analysis_data.get("key_themes", [])
            
            # Shot 1 - Creative Generation estilo Saul Bass
            if len(story_summary) > 100:
                story_summary = story_summary[:100] + "..."
            
            # Crear concepto dramático y abstracto
            base_concept = f"A 2D editorial illustration inspired by Saul Bass, featuring minimalist and abstract design with dramatic tension"
            
            # Crear metáfora visual basada en el contenido Y el título del archivo
            story_title = request.analysis_data.get("story_name", "")
            metaphor_concept = self._create_visual_metaphor(story_summary, key_themes, story_title)
            
            # Aplicar elemento Visual DNA para dramatismo
            if request.visual_dna_element and request.visual_dna_element != VisualDNAElement.NONE:
                enhanced_prompt = self.visual_dna_engine.apply_element(
                    base_concept + ". " + metaphor_concept, request.visual_dna_element
                )
            else:
                enhanced_prompt = base_concept + ". " + metaphor_concept
            
            # Finalizar con estilo Saul Bass
            final_prompt = enhanced_prompt + ". The composition uses flat geometric shapes, bold outlines, and high contrast, with every element simplified to its essential form, evoking abstract financial storytelling. Palette: black, gold, red, white. Mood: dramatic, abstract, minimalist, cinematic."
            
            shot = PromptShot(
                shot_type=PromptShotType.INITIAL,
                prompt_text=final_prompt,
                tokens_used=len(final_prompt),
                metadata={
                    "story_themes": key_themes,
                    "visual_dna_element": request.visual_dna_element.value if request.visual_dna_element else "none"
                }
            )
            
            self.logger.log_agent_interaction(
                "TwoShotPrompting",
                f"Initial shot created: {len(final_prompt)} chars",
                f"Visual DNA Element: {request.visual_dna_element.value if request.visual_dna_element else 'none'}",
                "shot1"
            )
            
            return shot
            
        except Exception as e:
            self.logger.log_error("TwoShotPrompting", f"Initial shot creation failed: {e}", "", "shot1")
            return None
    
    async def _create_refinement_shot(self, initial_shot: PromptShot, 
                                    request: TwoShotRequest,
                                    brand_profile: Dict[str, Any]) -> Optional[PromptShot]:
        """
        Shot 2: Refinamiento con brand compliance.
        """
        try:
            # Shot 2 - Professional Polish estilo Saul Bass con Brand Compliance
            shot2_intro = "Apply Novatide Visual DNA v2.0 refinements while preserving Saul Bass-inspired minimalism and abstract editorial style."
            
            # Elementos de branding específicos
            brand_elements = f"Use a flat mustard yellow background with bold black outlines. Position information banners strategically"
            
            # Crear etiquetas de información financiera basadas en el contenido Y título
            story_summary = request.analysis_data.get("summary", "")
            story_title = request.analysis_data.get("story_name", "")
            info_labels = self._create_info_labels(story_summary, story_title)
            
            # Guía Visual DNA específica
            if request.visual_dna_element and request.visual_dna_element != VisualDNAElement.NONE:
                element_guidance = self.visual_dna_engine.get_refinement_guidance(
                    request.visual_dna_element
                )
            else:
                element_guidance = "maintain strict grid alignment and visual balance"
            
            # Aplicar colores de marca Novatide
            brand_colors = "using Novatide brand colors: mustard background, bold black outlines, red accent elements"
            
            # Finalizar con estilo técnico
            final_style = "Overall style: 2D, minimalist, abstract, dramatic, editorial, with strong geometric forms, bold outlines, and a limited palette (black, gold, red, mustard) for maximum visual impact"
            
            # Construir prompt final Shot 2
            final_refinement = f"{shot2_intro} {brand_elements}. {info_labels} {element_guidance}, {brand_colors}. {final_style}."
            
            # Validación contra perfil de marca
            validation_issues = self.brand_engine.validate_prompt(final_refinement, brand_profile)
            
            if validation_issues:
                self.logger.log_validation_result(
                    "TwoShotPrompting",
                    {"validation_issues": validation_issues, "passed": False}
                )
            
            shot = PromptShot(
                shot_type=PromptShotType.REFINEMENT,
                prompt_text=final_refinement,
                tokens_used=len(final_refinement),
                metadata={
                    "brand_applied": brand_profile["brandName"],
                    "validation_issues": validation_issues
                }
            )
            
            self.logger.log_agent_interaction(
                "TwoShotPrompting",
                f"Refinement shot created: {len(final_refinement)} chars",
                f"Validation issues: {len(validation_issues)}",
                "shot2"
            )
            
            return shot
            
        except Exception as e:
            self.logger.log_error("TwoShotPrompting", f"Refinement shot creation failed: {e}", "", "shot2")
            return None
    
    def _create_visual_metaphor(self, story_summary: str, themes: List[str], story_title: str = "") -> str:
        """Crea analogías visuales específicas para cada historia individual."""
        
        # Combinar contenido para análisis (incluyendo título del archivo)
        content_text = (story_summary + " " + " ".join(themes) + " " + story_title).lower()
        
        # ANALOGÍAS ESPECÍFICAS POR HISTORIA
        
        # 1. Bitcoin $120K - Analogía: Crypto Week como catapulta
        if any(word in content_text for word in ['120', '120k', 'crypto week', 'bitcoin price']):
            return """A massive golden Bitcoin coin sits at the end of a stark black catapult arm. The other end displays "CRYPTO WEEK" in bold geometric lettering, weighted down by multiple black institutional building shapes. Red tension lines radiate from the fulcrum point, suggesting the enormous pressure building up. The Bitcoin appears moments away from being launched skyward, with "$120K" target floating above as a geometric red ring"""
        
        # 3. MicroStrategy Reverse - Analogía: Báscula de intercambio (PRIORIDAD ALTA)
        elif any(word in content_text for word in ['microstrategy', 'reverse', 'bit digital', '280 bitcoin', 'ether war chest']):
            return """A dramatic black balance scale with "280 BTC" stacked as golden geometric cubes on the left side, while "$173M ETH" appears as silver geometric shapes on the right. A corporate building silhouette (representing Bit Digital) stands at the fulcrum, actively shifting the balance. Red arrows show the direction of exchange, with "REVERSE STRATEGY" displayed as bold geometric text"""
        
        # 2. Ether Supply Siphon - Analogía: ETF como aspiradora gigante
        elif any(word in content_text for word in ['ether', 'supply siphon', 'etf', 'yield hunger', '6.8%']):
            return """A colossal black vacuum tube labeled "SPOT ETF" drains golden Ethereum symbols from a geometric pool below. The suction creates dramatic spiral motion lines in red and gold. Percentage indicators "6.8%" float as bold geometric numbers. Corporate building silhouettes feed additional tubes into the main siphon, representing institutional hunger for yield"""
        
        # 4. Pump.fun Meme-Fi - Analogía: Máquina de momentum retail
        elif any(word in content_text for word in ['pump.fun', 'meme-fi', 'liquidity bet', 'kolscan']):
            return """A geometric rocket ship labeled "PUMP.FUN" launches from a crowd of small black silhouettes representing retail investors. Golden fuel streams spell out "MEME-FI" as they propel the rocket upward. Red liquidity lines connect the crowd to the rocket, showing the flow of retail momentum. Abstract dollar signs and crypto symbols create a dramatic trail in the rocket's wake"""
        
        # 5. Bitcoin Treasury Boom - Analogía: Bomba de tiempo corporativa
        elif any(word in content_text for word in ['treasury boom', 'bites back', 'corporate bitcoin']):
            return """A black geometric bomb with "CORPORATE BTC" written on its side sits atop a stack of golden Bitcoin symbols. Red timer lines count down around the bomb's edge. Corporate building silhouettes surround the composition, connected by red warning lines. The entire scene suggests the growing tension between corporate Bitcoin accumulation and potential market consequences"""
        
        # 6. Bitcoin Wrapped - Analogía: Bitcoin como regalo envuelto
        elif any(word in content_text for word in ['bitcoin wrapped', 'wbtc', 'ethereum network']):
            return """A large golden Bitcoin symbol wrapped in black geometric ribbons, sitting on the Ethereum platform represented as a stark black pedestal. Red connecting lines flow between the wrapped Bitcoin and various DeFi protocol symbols floating around it. The composition suggests Bitcoin being "packaged" for use in the Ethereum ecosystem"""
        
        # 7. Solana Speed Test - Analogía: Pista de carreras de velocidad
        elif any(word in content_text for word in ['solana', 'speed test', 'trillion', 'handle']):
            return """A sleek black race track curves dramatically upward, with "SOLANA" written along its length. A golden speed indicator shows "$1.4T" as the finish line marker. Red velocity lines streak across the composition, suggesting extreme speed. Geometric speedometer elements and racing flags create dramatic tension around the track"""
        
        # 8. FTX Solana Overhang - Analogía: Espada de Damocles
        elif any(word in content_text for word in ['ftx', 'overhang', 'solana liquidation']):
            return """A sharp black sword labeled "FTX LIQUIDATION" hangs by a thin red thread above golden Solana tokens scattered below. The sword creates dramatic shadows over the Solana symbols. Corporate silhouettes in the background watch nervously as the thread appears to be fraying. Red tension lines connect the sword to various market pressure points"""
        
        # 9. Platforms as Portfolios - Analogía: Plataformas como carteras de inversión
        elif any(word in content_text for word in ['platforms', 'portfolios', 'ecosystem investing']):
            return """Multiple geometric platform shapes (represented as black rectangular foundations) each support different golden asset symbols. Red connecting bridges link the platforms, showing portfolio diversification. A large corporate silhouette oversees the entire structure like a portfolio manager. Dynamic balance lines suggest the strategic positioning of assets across platforms"""
        
        # Metáfora de respaldo mejorada
        else:
            # Analizar palabras clave específicas para crear metáfora más personalizada
            if 'adoption' in content_text:
                return """A massive golden bridge spans between two black geometric structures labeled "TRADITIONAL FINANCE" and "CRYPTO". Corporate building silhouettes march across the bridge in formation. Red adoption metrics flow beneath the bridge like a river, suggesting the growing institutional movement"""
            elif 'market' in content_text and 'volatility' in content_text:
                return """A dramatic black seismograph needle traces violent red market movements on a golden background. Corporate building silhouettes wobble with each market tremor. The composition captures the moment of maximum market tension with bold geometric shock waves radiating outward"""
            else:
                return """A stark black lever labeled "INSTITUTIONAL CAPITAL" applies pressure to a golden fulcrum point. On one side, traditional finance symbols balance precariously, while crypto symbols rise on the other. Red tension lines suggest the tipping point of financial transformation"""
    
    def _create_info_labels(self, story_summary: str, story_title: str = "") -> str:
        """Crea etiquetas de información específicas para cada historia."""
        content_text = (story_summary + " " + story_title).lower()
        
        # ETIQUETAS ESPECÍFICAS POR HISTORIA
        
        # 1. Bitcoin $120K Crypto Week
        if any(phrase in content_text for phrase in ['120', 'crypto week', 'bitcoin price']):
            return 'Add information banners: Top banner with "BTC → $120K?" in bold red text, bottom banner with "Crypto Week Catalyst" in black text on mustard background.'
        
        # 2. Ether Supply Siphon ETF
        elif any(phrase in content_text for phrase in ['supply siphon', 'etf', '6.8%', 'ether']):
            return 'Add information banners: Top banner with "6.8% Supply Drain" in bold red text, bottom banner with "ETF Siphon Effect" in black text on mustard background.'
        
        # 3. MicroStrategy Reverse - Bit Digital
        elif any(phrase in content_text for phrase in ['microstrategy', 'reverse', 'bit digital', '280 bitcoin']):
            return 'Add information banners: Top banner with "280 BTC → ETH" in bold red text, bottom banner with "Reverse Strategy Play" in black text on mustard background.'
        
        # 4. Pump.fun Meme-Fi
        elif any(phrase in content_text for phrase in ['pump.fun', 'meme-fi', 'kolscan']):
            return 'Add information banners: Top banner with "Meme-Fi Rocket" in bold red text, bottom banner with "Retail Liquidity Bet" in black text on mustard background.'
        
        # 5. Treasury Boom Bites Back
        elif any(phrase in content_text for phrase in ['treasury boom', 'bites back', 'corporate bitcoin']):
            return 'Add information banners: Top banner with "Treasury Bomb?" in bold red text, bottom banner with "Corporate Risk Rising" in black text on mustard background.'
        
        # 6. Bitcoin Wrapped
        elif any(phrase in content_text for phrase in ['wrapped', 'wbtc', 'ethereum network']):
            return 'Add information banners: Top banner with "BTC Wrapped" in bold red text, bottom banner with "Cross-Chain Bridge" in black text on mustard background.'
        
        # 7. Solana Speed Test
        elif any(phrase in content_text for phrase in ['solana', 'speed test', 'trillion']):
            return 'Add information banners: Top banner with "$1.4T Speed Test" in bold red text, bottom banner with "Solana Under Pressure" in black text on mustard background.'
        
        # 8. FTX Solana Overhang
        elif any(phrase in content_text for phrase in ['ftx', 'overhang', 'liquidation']):
            return 'Add information banners: Top banner with "FTX Sword" in bold red text, bottom banner with "Liquidation Threat" in black text on mustard background.'
        
        # 9. Platforms as Portfolios
        elif any(phrase in content_text for phrase in ['platforms', 'portfolios', 'ecosystem']):
            return 'Add information banners: Top banner with "Platform = Portfolio" in bold red text, bottom banner with "Ecosystem Strategy" in black text on mustard background.'
        
        # Respaldo mejorado
        else:
            if 'adoption' in content_text:
                return 'Add information banners: Top banner with "Mass Adoption" in bold red text, bottom banner with "Institutional Bridge" in black text on mustard background.'
            elif 'market' in content_text:
                return 'Add information banners: Top banner with "Market Shift" in bold red text, bottom banner with "Volatility Alert" in black text on mustard background.'
            else:
                return 'Add information banners: Top banner with "Crypto Evolution" in bold red text, bottom banner with "Finance Revolution" in black text on mustard background.'
    
    def _calculate_brand_compliance(self, prompt: str, brand_profile: Dict[str, Any]) -> float:
        """Calcula score de compliance con marca (0-100)."""
        score = 50.0  # Base score
        
        # Verificar mención de colores de marca
        primary_color = brand_profile.get("colors", {}).get("primary", "")
        if primary_color.lower() in prompt.lower() or "brand color" in prompt.lower():
            score += 20.0
        
        # Verificar elementos de estilo
        styles = brand_profile.get("styleDescriptors", [])
        style_matches = sum(1 for style in styles if style.lower() in prompt.lower())
        if style_matches > 0:
            score += min(20.0, style_matches * 7.0)
        
        # Verificar ausencia de contenido prohibido
        forbidden = brand_profile.get("forbiddenContent", [])
        forbidden_found = sum(1 for item in forbidden if item.lower() in prompt.lower())
        score -= forbidden_found * 10.0
        
        # Verificar elementos requeridos
        required = brand_profile.get("requiredElements", [])
        required_hints = sum(1 for req in required 
                           if any(word in prompt.lower() for word in req.lower().split()[:2]))
        if required_hints > 0:
            score += min(10.0, required_hints * 3.0)
        
        return max(0.0, min(100.0, score))
    
    def _calculate_visual_dna_quality(self, prompt: str, element: Optional[VisualDNAElement]) -> float:
        """Calcula score de calidad Visual DNA (0-100)."""
        score = 40.0  # Base score
        
        # Keywords Visual DNA
        visual_dna_keywords = [
            "flat design", "blueprint", "illustration", "orthographic",
            "professional", "quality", "editorial", "minimalist",
            "geometric", "technical"
        ]
        
        keyword_matches = sum(1 for keyword in visual_dna_keywords if keyword in prompt.lower())
        score += min(30.0, keyword_matches * 4.0)
        
        # Bonus por elemento específico
        if element and element != VisualDNAElement.NONE:
            if element.value.replace('_', ' ') in prompt.lower():
                score += 30.0
        
        # Penalización por elementos prohibidos
        forbidden_visual_elements = [
            "cinematic", "dynamic", "motion", "3d", "photography"
        ]
        
        forbidden_matches = sum(1 for forbidden in forbidden_visual_elements if forbidden in prompt.lower())
        score -= forbidden_matches * 10.0
        
        return max(0.0, min(100.0, score))
