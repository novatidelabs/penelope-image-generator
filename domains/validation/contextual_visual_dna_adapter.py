"""
🎨 CONTEXTUAL VISUAL DNA ADAPTER
================================

Sistema que adapta las reglas de Visual DNA al contenido específico de cada top story,
manteniendo la coherencia de branding pero siendo relevante al contenido.

Author: AI Assistant for Novatide Labs
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import time
from utils.config_loader import load_configuration
from agents.observability_logger import ObservabilityLoggerAgent
from domains.validation.visual_dna_validator import VisualDNAValidator, VisualDNAProfile


@dataclass
class StoryContext:
    """Contexto específico de una historia para adaptación visual."""
    
    # Contenido de la historia
    story_title: str
    main_topic: str
    key_concepts: List[str]
    sentiment: str
    
    # Elementos visuales sugeridos
    primary_metaphor: str
    visual_elements: List[str]
    data_type: Optional[str] = None
    industry_focus: Optional[str] = None
    
    # Adaptaciones específicas
    color_emphasis: Optional[str] = None  # Qué color enfatizar del palette oficial
    layout_style: Optional[str] = None    # Cómo adaptar el layout
    icon_style: Optional[str] = None      # Qué iconografía usar


class ContextualVisualDNAAdapter:
    """
    Adapta las reglas de Visual DNA al contenido específico de cada historia.
    
    Mantiene 100% compliance con Visual DNA pero personaliza:
    - Metáforas visuales relevantes al contenido
    - Énfasis en colores oficiales según el tema
    - Iconografía específica pero dentro del blueprint style
    - Layout adaptado al tipo de información
    """
    
    def __init__(self):
        self.config = load_configuration()
        self.logger = ObservabilityLoggerAgent()
        self.visual_dna = VisualDNAValidator()
        self.profile = VisualDNAProfile()
        
        # Mapeo de temas a adaptaciones visuales
        self.theme_adaptations = {
            "bitcoin": {
                "color_emphasis": "pumpkin",  # Orange para Bitcoin
                "metaphors": ["digital_vault", "network_nodes", "cryptographic_keys", "blockchain_links"],
                "icons": ["shield", "lock", "network", "chart_up"],
                "layout": "data_focused"
            },
            "ethereum": {
                "color_emphasis": "selective_yellow",  # Yellow para Ethereum
                "metaphors": ["smart_contracts", "gas_pipeline", "virtual_machine", "consensus_mechanism"],
                "icons": ["gear", "pipeline", "code", "stack"],
                "layout": "process_focused"
            },
            "defi": {
                "color_emphasis": "pumpkin",
                "metaphors": ["liquidity_pools", "yield_farming", "protocol_layers", "composability"],
                "icons": ["pool", "farm", "layers", "puzzle"],
                "layout": "system_focused"
            },
            "regulation": {
                "color_emphasis": "white",  # Neutral para regulación
                "metaphors": ["legal_framework", "compliance_structure", "regulatory_sandbox", "policy_grid"],
                "icons": ["scale", "document", "building", "grid"],
                "layout": "structure_focused"
            },
            "market": {
                "color_emphasis": "pumpkin",
                "metaphors": ["market_dynamics", "price_discovery", "supply_demand", "trend_analysis"],
                "icons": ["chart", "arrow", "balance", "trend"],
                "layout": "data_focused"
            },
            "corporate": {
                "color_emphasis": "selective_yellow",
                "metaphors": ["treasury_strategy", "balance_sheet", "risk_management", "asset_allocation"],
                "icons": ["briefcase", "bank", "shield", "pie_chart"],
                "layout": "business_focused"
            }
        }
        
        print("🎨 Contextual Visual DNA Adapter initialized")
    
    def analyze_story_context(self, story_content: str, story_title: str, analysis_data: Dict[str, Any]) -> StoryContext:
        """
        Analiza el contexto de la historia para determinar adaptaciones visuales.
        
        Args:
            story_content: Contenido completo de la historia
            story_title: Título de la historia
            analysis_data: Datos de análisis previo
            
        Returns:
            StoryContext con las adaptaciones contextuales
        """
        start_time = time.time()
        
        print(f"🔍 Analyzing story context for Visual DNA adaptation...")
        
        # Extraer elementos clave del contenido
        main_topic = self._extract_main_topic(story_content, story_title)
        key_concepts = self._extract_key_concepts(story_content)
        sentiment = analysis_data.get('sentiment', {}).get('overall', 'neutral')
        
        # Determinar metáforas y elementos visuales relevantes
        primary_metaphor = self._determine_primary_metaphor(main_topic, key_concepts)
        visual_elements = self._suggest_visual_elements(main_topic, key_concepts)
        
        # Obtener adaptaciones específicas del tema
        theme_adaptation = self._get_theme_adaptation(main_topic)
        
        context = StoryContext(
            story_title=story_title,
            main_topic=main_topic,
            key_concepts=key_concepts,
            sentiment=sentiment,
            primary_metaphor=primary_metaphor,
            visual_elements=visual_elements,
            color_emphasis=theme_adaptation.get("color_emphasis"),
            layout_style=theme_adaptation.get("layout"),
            icon_style=theme_adaptation.get("icons", [])[:3]  # Máximo 3 iconos
        )
        
        processing_time = time.time() - start_time
        print(f"✅ Story context analyzed in {processing_time:.2f}s")
        print(f"🎯 Primary metaphor: {primary_metaphor}")
        print(f"🎨 Color emphasis: {context.color_emphasis}")
        print(f"📐 Layout style: {context.layout_style}")
        
        return context
    
    def _extract_main_topic(self, content: str, title: str) -> str:
        """Extrae el tema principal de la historia."""
        content_lower = (title + " " + content).lower()
        
        # Detectar temas principales
        if any(term in content_lower for term in ["bitcoin", "btc"]):
            return "bitcoin"
        elif any(term in content_lower for term in ["ethereum", "eth", "ether"]):
            return "ethereum"
        elif any(term in content_lower for term in ["defi", "decentralized finance", "protocol", "yield"]):
            return "defi"
        elif any(term in content_lower for term in ["regulation", "regulatory", "compliance", "law", "legal"]):
            return "regulation"
        elif any(term in content_lower for term in ["market", "price", "trading", "volume", "chart"]):
            return "market"
        elif any(term in content_lower for term in ["corporate", "treasury", "company", "enterprise", "business"]):
            return "corporate"
        else:
            return "general"
    
    def _extract_key_concepts(self, content: str) -> List[str]:
        """Extrae conceptos clave del contenido."""
        # Palabras clave financieras y de crypto
        key_terms = [
            "adoption", "infrastructure", "innovation", "security", "scalability",
            "liquidity", "volatility", "institutional", "retail", "investment",
            "technology", "blockchain", "smart contracts", "consensus", "mining",
            "staking", "governance", "tokenization", "interoperability", "custody"
        ]
        
        content_lower = content.lower()
        found_concepts = []
        
        for term in key_terms:
            if term in content_lower:
                found_concepts.append(term)
        
        # Limitar a 5 conceptos más relevantes
        return found_concepts[:5]
    
    def _determine_primary_metaphor(self, main_topic: str, key_concepts: List[str]) -> str:
        """Determina la metáfora visual principal para la historia."""
        topic_metaphors = {
            "bitcoin": "digital_fortress",
            "ethereum": "smart_engine", 
            "defi": "liquidity_ecosystem",
            "regulation": "legal_framework",
            "market": "price_discovery_mechanism", 
            "corporate": "treasury_vault",
            "general": "financial_architecture"
        }
        
        return topic_metaphors.get(main_topic, "financial_innovation")
    
    def _suggest_visual_elements(self, main_topic: str, key_concepts: List[str]) -> List[str]:
        """Sugiere elementos visuales específicos para el contenido."""
        base_elements = ["charts", "icons", "geometric_shapes"]
        
        topic_elements = {
            "bitcoin": ["network_nodes", "cryptographic_patterns", "security_shields"],
            "ethereum": ["smart_contract_flow", "gas_efficiency_metrics", "consensus_visualization"],
            "defi": ["protocol_layers", "yield_curves", "liquidity_flows"],
            "regulation": ["compliance_frameworks", "legal_structures", "policy_grids"],
            "market": ["price_charts", "volume_indicators", "trend_analysis"],
            "corporate": ["balance_sheets", "treasury_allocation", "risk_metrics"],
            "general": ["data_visualization", "process_flow", "system_architecture"]
        }
        
        specific_elements = topic_elements.get(main_topic, ["data_points"])
        return base_elements + specific_elements
    
    def _get_theme_adaptation(self, main_topic: str) -> Dict[str, Any]:
        """Obtiene las adaptaciones específicas para el tema."""
        return self.theme_adaptations.get(main_topic, {
            "color_emphasis": "pumpkin",
            "metaphors": ["financial_innovation"],
            "icons": ["chart", "gear", "network"],
            "layout": "balanced"
        })
    
    def create_contextual_visual_dna_prompt(self, story_context: StoryContext, base_prompt: str) -> str:
        """
        Crea un prompt Visual DNA contextualmente adaptado.
        
        Args:
            story_context: Contexto de la historia
            base_prompt: Prompt base de Visual DNA
            
        Returns:
            Prompt Visual DNA adaptado al contenido específico
        """
        print(f"🎨 Creating contextual Visual DNA prompt...")
        
        # Obtener configuración de color basada en el tema
        emphasized_color = self.profile.official_colors.get(story_context.color_emphasis, "#ff6c0d")
        
        # Crear adaptaciones contextuales
        contextual_additions = f"""

CONTEXTUAL ADAPTATIONS FOR STORY: "{story_context.story_title}"
================================================================

CONTENT THEME: {story_context.main_topic.upper()}
PRIMARY METAPHOR: {story_context.primary_metaphor}

VISUAL ELEMENTS SPECIFIC TO CONTENT:
- Main visual metaphor: {story_context.primary_metaphor}
- Key concepts to represent: {', '.join(story_context.key_concepts)}
- Suggested visual elements: {', '.join(story_context.visual_elements[:3])}

COLOR EMPHASIS (within official palette):
- Emphasized accent: {emphasized_color} ({story_context.color_emphasis})
- Use this color for primary data points, key elements, and focal areas
- Maintain full Visual DNA compliance while emphasizing story relevance

ICONOGRAPHY ADAPTATION:
- Icon style: {story_context.icon_style} (maximum 3 icons)
- Icons should relate to: {story_context.main_topic}
- Maintain blueprint/technical aesthetic as per Visual DNA Rule 3.10

LAYOUT ADAPTATION:
- Layout emphasis: {story_context.layout_style}
- Adapt grid positioning to highlight story-specific data
- Maintain φ-grid positioning and 16:9 aspect ratio

CONTENT RELEVANCE REQUIREMENTS:
- Visual must clearly relate to: {story_context.story_title}
- Include data/concepts specific to the story content
- Avoid generic financial imagery - be story-specific
- Maintain professional Novatide branding throughout

"""
        
        # Combinar prompt base con adaptaciones contextuales
        enhanced_prompt = base_prompt + contextual_additions
        
        print(f"✅ Contextual prompt created")
        print(f"🎯 Theme: {story_context.main_topic}")
        print(f"🎨 Color emphasis: {story_context.color_emphasis}")
        print(f"📊 Layout style: {story_context.layout_style}")
        
        return enhanced_prompt
    
    def validate_contextual_compliance(self, prompt: str, story_context: StoryContext) -> Dict[str, Any]:
        """
        Valida que el prompt mantenga compliance Visual DNA Y relevancia contextual.
        
        Args:
            prompt: Prompt a validar
            story_context: Contexto de la historia
            
        Returns:
            Resultado de validación con scores separados
        """
        # Validación Visual DNA estándar
        dna_validation = self.visual_dna.validate_prompt_full_compliance(prompt)
        
        # Validación de relevancia contextual
        contextual_score = self._validate_contextual_relevance(prompt, story_context)
        
        # Score combinado
        combined_score = (dna_validation['compliance_score'] + contextual_score) / 2
        
        return {
            "visual_dna_compliance": dna_validation['compliance_score'],
            "contextual_relevance": contextual_score,
            "combined_score": combined_score,
            "visual_dna_violations": dna_validation.get('violations', []),
            "contextual_suggestions": self._get_contextual_suggestions(story_context),
            "alignment_level": self._get_alignment_level(combined_score)
        }
    
    def _validate_contextual_relevance(self, prompt: str, story_context: StoryContext) -> float:
        """Valida que el prompt sea relevante al contexto de la historia."""
        relevance_score = 0
        
        # Verificar presencia del tema principal
        if story_context.main_topic.lower() in prompt.lower():
            relevance_score += 25
        
        # Verificar conceptos clave
        concept_mentions = sum(1 for concept in story_context.key_concepts if concept.lower() in prompt.lower())
        relevance_score += min(concept_mentions * 10, 30)
        
        # Verificar metáfora principal
        if story_context.primary_metaphor.lower().replace('_', ' ') in prompt.lower():
            relevance_score += 20
        
        # Verificar elementos visuales específicos
        element_mentions = sum(1 for element in story_context.visual_elements if element.lower().replace('_', ' ') in prompt.lower())
        relevance_score += min(element_mentions * 5, 25)
        
        return min(relevance_score, 100)
    
    def _get_contextual_suggestions(self, story_context: StoryContext) -> List[str]:
        """Genera sugerencias para mejorar la relevancia contextual."""
        suggestions = []
        
        suggestions.append(f"Include visual representation of: {story_context.primary_metaphor}")
        suggestions.append(f"Emphasize {story_context.color_emphasis} color for story-specific elements")
        suggestions.append(f"Incorporate iconography related to: {story_context.main_topic}")
        
        if story_context.key_concepts:
            suggestions.append(f"Visualize key concepts: {', '.join(story_context.key_concepts[:3])}")
        
        return suggestions
    
    def _get_alignment_level(self, score: float) -> str:
        """Determina el nivel de alineación basado en el score combinado."""
        if score >= 90:
            return "Excellent Visual DNA + Contextual Alignment"
        elif score >= 75:
            return "Good Visual DNA + Contextual Alignment"
        elif score >= 60:
            return "Acceptable Visual DNA + Contextual Alignment"
        else:
            return "Needs Improvement - Visual DNA + Contextual Alignment"


if __name__ == "__main__":
    # Test del sistema contextual
    adapter = ContextualVisualDNAAdapter()
    
    # Ejemplo de uso
    test_story = """
    Bitcoin adoption among major corporations has reached unprecedented levels, 
    with Fortune 500 companies viewing cryptocurrency as a legitimate treasury asset.
    """
    
    test_context = adapter.analyze_story_context(
        test_story, 
        "Corporate Bitcoin Adoption Accelerates", 
        {"sentiment": {"overall": "positive"}}
    )
    
    print(f"\\n🎯 Test Context: {test_context}")
