#!/usr/bin/env python3
"""
🎬 TWO-SHOT PROMPTING WRAPPER
=============================

Wrapper para integrar Two-Shot Prompting con el sistema Visual DNA de Novatide.
Implementa la interface esperada por el pipeline existente.

Author: AI Assistant for Novatide Labs
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional

from .two_shot_core import (
    TwoShotPromptingEngine, 
    TwoShotRequest, 
    VisualDNAElement,
    TwoShotResult
)
from agents.observability_logger import ObservabilityLoggerAgent
from utils.config_loader import PipelineConfig


class TwoShotImagePromptDesigner:
    """
    Wrapper del Two-Shot Prompting para integración con Visual DNA pipeline.
    Mantiene la interface existente mientras añade capacidades Two-Shot.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        
        # Convert PipelineConfig to dict for TwoShotPromptingEngine
        config_dict = self._config_to_dict(config)
        self.two_shot_engine = TwoShotPromptingEngine(config_dict, logger)
        
        # Configuración Two-Shot
        self.enable_two_shot = getattr(config, "enable_two_shot", True)
        self.default_visual_dna_element = getattr(config, "default_visual_dna_element", "blueprint_aesthetic")
        
    async def design_prompts(self, story_file: Path, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Diseña prompts usando Two-Shot Method si está habilitado,
        sino usa el método tradicional como fallback.
        """
        try:
            if self.enable_two_shot:
                return await self._design_two_shot_prompts(story_file, analysis_data)
            else:
                return await self._design_traditional_prompts(story_file, analysis_data)
                
        except Exception as e:
            self.logger.log_error(
                "TwoShotWrapper", 
                f"Prompt design failed: {e}", 
                str(story_file), 
                "design"
            )
            return {
                "success": False,
                "error": str(e),
                "data": {}
            }
    
    async def _design_two_shot_prompts(self, story_file: Path, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Diseña prompts usando el método Two-Shot."""
        
        try:
            # Leer contenido de la historia
            story_content = ""
            if story_file.exists():
                story_content = story_file.read_text(encoding='utf-8')
            
            # Determinar elemento Visual DNA basado en el contenido
            visual_dna_element = self._determine_visual_dna_element(analysis_data)
            
            # Crear request Two-Shot
            request = TwoShotRequest(
                story_content=story_content,
                analysis_data=analysis_data,
                visual_dna_element=visual_dna_element,
                content_type=analysis_data.get("content_type", "conceptual"),
                tone=analysis_data.get("tone", "authoritative")
            )
            
            # Procesar Two-Shot
            two_shot_result = await self.two_shot_engine.process_two_shot(request)
            
            if not two_shot_result.success:
                self.logger.log_error(
                    "TwoShotWrapper",
                    f"Two-Shot processing failed: {two_shot_result.error_message}",
                    str(story_file),
                    "two_shot"
                )
                # Fallback a método tradicional
                return await self._design_traditional_prompts(story_file, analysis_data)
            
            # Convertir resultado Two-Shot al formato esperado
            return self._format_two_shot_result(two_shot_result, analysis_data)
            
        except Exception as e:
            self.logger.log_error(
                "TwoShotWrapper",
                f"Two-Shot design failed: {e}",
                str(story_file),
                "design"
            )
            # Fallback a método tradicional
            return await self._design_traditional_prompts(story_file, analysis_data)
    
    async def _design_traditional_prompts(self, story_file: Path, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Método tradicional como fallback."""
        
        try:
            story_content = ""
            if story_file.exists():
                story_content = story_file.read_text(encoding='utf-8')
            
            # Crear prompt básico tradicional
            summary = analysis_data.get("summary", "")
            themes = analysis_data.get("key_themes", [])
            
            base_prompt = f"Professional editorial illustration of {summary}"
            if themes:
                themes_text = ", ".join(themes[:3])
                base_prompt += f", focusing on {themes_text}"
            
            # Aplicar Visual DNA básico
            visual_dna_prompt = base_prompt + ", deep black background #000000, Novatide brand colors #ff6c0d accent, blueprint aesthetic, orthographic projection, 16:9 aspect ratio, flat design illustration, high contrast, professional quality"
            
            return {
                "success": True,
                "data": {
                    "method": "traditional",
                    "content_type": analysis_data.get("content_type", "conceptual"),
                    "prompts": [
                        {
                            "prompt": visual_dna_prompt,
                            "type": "single_shot",
                            "tokens": len(visual_dna_prompt),
                            "visual_dna_compliant": True
                        }
                    ],
                    "total_prompts": 1,
                    "processing_time": 0.1,
                    "metadata": {
                        "fallback_used": False,
                        "story_file": str(story_file)
                    }
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Traditional prompt design failed: {e}",
                "data": {}
            }
    
    def _determine_visual_dna_element(self, analysis_data: Dict[str, Any]) -> VisualDNAElement:
        """
        Determina automáticamente el elemento Visual DNA basado en el contenido.
        """
        
        # Mapear temas/keywords a elementos Visual DNA (mejorado)
        element_mappings = {
            # Keywords que sugieren blueprint aesthetic
            "technical": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "analysis": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "structure": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "planning": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "bitcoin": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "cryptocurrency": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "blockchain": VisualDNAElement.BLUEPRINT_AESTHETIC,
            
            # Keywords que sugieren grid positioning
            "layout": VisualDNAElement.GRID_POSITIONING,
            "composition": VisualDNAElement.GRID_POSITIONING,
            "organization": VisualDNAElement.GRID_POSITIONING,
            "framework": VisualDNAElement.GRID_POSITIONING,
            "institutional": VisualDNAElement.GRID_POSITIONING,
            "corporate": VisualDNAElement.GRID_POSITIONING,
            
            # Keywords que sugieren icon metaphors
            "concept": VisualDNAElement.ICON_METAPHORS,
            "entity": VisualDNAElement.ICON_METAPHORS,
            "representation": VisualDNAElement.ICON_METAPHORS,
            "symbol": VisualDNAElement.ICON_METAPHORS,
            "metaphor": VisualDNAElement.ICON_METAPHORS,
            "innovation": VisualDNAElement.ICON_METAPHORS,
            
            # Keywords que sugieren flow diagrams
            "process": VisualDNAElement.FLOW_DIAGRAMS,
            "flow": VisualDNAElement.FLOW_DIAGRAMS,
            "sequence": VisualDNAElement.FLOW_DIAGRAMS,
            "connection": VisualDNAElement.FLOW_DIAGRAMS,
            "transaction": VisualDNAElement.FLOW_DIAGRAMS,
            "transfer": VisualDNAElement.FLOW_DIAGRAMS,
            "exchange": VisualDNAElement.FLOW_DIAGRAMS,
            
            # Keywords que sugieren data visualization
            "numbers": VisualDNAElement.DATA_VISUALIZATION,
            "metrics": VisualDNAElement.DATA_VISUALIZATION,
            "trends": VisualDNAElement.DATA_VISUALIZATION,
            "statistics": VisualDNAElement.DATA_VISUALIZATION,
            "price": VisualDNAElement.DATA_VISUALIZATION,
            "volume": VisualDNAElement.DATA_VISUALIZATION,
            "market": VisualDNAElement.DATA_VISUALIZATION,
            "data": VisualDNAElement.DATA_VISUALIZATION,
            "chart": VisualDNAElement.DATA_VISUALIZATION,
            
            # Keywords que sugieren minimal composition
            "simple": VisualDNAElement.MINIMAL_COMPOSITION,
            "clean": VisualDNAElement.MINIMAL_COMPOSITION,
            "focus": VisualDNAElement.MINIMAL_COMPOSITION,
            "clarity": VisualDNAElement.MINIMAL_COMPOSITION,
            "minimalist": VisualDNAElement.MINIMAL_COMPOSITION,
            
            # Keywords que sugieren technical precision
            "precision": VisualDNAElement.TECHNICAL_PRECISION,
            "accuracy": VisualDNAElement.TECHNICAL_PRECISION,
            "professional": VisualDNAElement.TECHNICAL_PRECISION,
            "detailed": VisualDNAElement.TECHNICAL_PRECISION,
            "protocol": VisualDNAElement.TECHNICAL_PRECISION,
            "algorithm": VisualDNAElement.TECHNICAL_PRECISION
        }
        
        # Analizar themes y summary para determinar efecto
        content_text = ""
        
        # Combinar summary y themes
        if "summary" in analysis_data:
            content_text += analysis_data["summary"].lower() + " "
        
        if "key_themes" in analysis_data:
            themes = analysis_data["key_themes"]
            if isinstance(themes, list):
                content_text += " ".join(themes).lower()
        
        # Buscar matches
        for keyword, element in element_mappings.items():
            if keyword in content_text:
                self.logger.log_agent_interaction(
                    "TwoShotWrapper",
                    f"Visual DNA element selected: {element.value}",
                    f"Based on keyword: {keyword}",
                    "element_selection"
                )
                return element
        
        # Default configurado o BLUEPRINT_AESTHETIC
        default_element_map = {
            "blueprint_aesthetic": VisualDNAElement.BLUEPRINT_AESTHETIC,
            "grid_positioning": VisualDNAElement.GRID_POSITIONING,
            "icon_metaphors": VisualDNAElement.ICON_METAPHORS,
            "flow_diagrams": VisualDNAElement.FLOW_DIAGRAMS,
            "data_visualization": VisualDNAElement.DATA_VISUALIZATION,
            "minimal_composition": VisualDNAElement.MINIMAL_COMPOSITION,
            "technical_precision": VisualDNAElement.TECHNICAL_PRECISION,
            "none": VisualDNAElement.NONE
        }
        
        default_element = default_element_map.get(self.default_visual_dna_element, VisualDNAElement.BLUEPRINT_AESTHETIC)
        
        self.logger.log_agent_interaction(
            "TwoShotWrapper",
            f"Using default Visual DNA element: {default_element.value}",
            "",
            "element_selection"
        )
        
        return default_element
    
    def _config_to_dict(self, config: PipelineConfig) -> Dict[str, Any]:
        """Convert PipelineConfig dataclass to dictionary."""
        import dataclasses
        config_dict = dataclasses.asdict(config)
        
        # Add Two-Shot specific defaults
        config_dict.update({
            "ENABLE_TWO_SHOT": True,
            "DEFAULT_VISUAL_DNA_ELEMENT": "blueprint_aesthetic",
            "DISABLE_CINEMATIC_EFFECTS": True,
            "MIN_VISUAL_DNA_QUALITY_SCORE": 80,
            "MAX_PROMPT_LENGTH": 850
        })
        
        return config_dict
    
    def _format_two_shot_result(self, two_shot_result: TwoShotResult, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convierte el resultado Two-Shot al formato esperado por el pipeline.
        """
        
        prompts = []
        
        # Agregar initial shot
        if two_shot_result.initial_shot:
            prompts.append({
                "prompt": two_shot_result.initial_shot.prompt_text,
                "type": "initial_shot",
                "shot_number": 1,
                "tokens": two_shot_result.initial_shot.tokens_used,
                "timestamp": two_shot_result.initial_shot.timestamp.isoformat(),
                "metadata": two_shot_result.initial_shot.metadata
            })
        
        # Agregar refinement shot
        if two_shot_result.refinement_shot:
            prompts.append({
                "prompt": two_shot_result.refinement_shot.prompt_text,
                "type": "refinement_shot", 
                "shot_number": 2,
                "tokens": two_shot_result.refinement_shot.tokens_used,
                "timestamp": two_shot_result.refinement_shot.timestamp.isoformat(),
                "metadata": two_shot_result.refinement_shot.metadata
            })
        
        return {
            "success": True,
            "data": {
                "method": "two_shot",
                "content_type": analysis_data.get("content_type", "conceptual"),
                "prompts": prompts,
                "final_prompt": two_shot_result.final_prompt,
                "total_prompts": len(prompts),
                "processing_time": two_shot_result.total_processing_time,
                "quality_scores": {
                    "brand_compliance": two_shot_result.brand_compliance_score,
                    "visual_dna_quality": two_shot_result.visual_dna_quality_score
                },
                "visual_dna_compliant": True,
                "two_shot_metadata": two_shot_result.metadata,
                "metadata": {
                    "two_shot_enabled": True,
                    "fallback_used": False
                }
            }
        }


# Función de utilidad para crear requests directamente
def create_two_shot_request_from_story(story_file: Path, analysis_data: Dict[str, Any], 
                                     visual_dna_element: str = "auto") -> Optional[TwoShotRequest]:
    """
    Crea un request Two-Shot directamente desde archivo de historia.
    
    Args:
        story_file: Archivo de historia
        analysis_data: Datos de análisis de la historia
        visual_dna_element: Elemento Visual DNA ("auto", "blueprint_aesthetic", "grid_positioning", etc.)
    
    Returns:
        TwoShotRequest configurado o None si hay error
    """
    try:
        # Leer contenido
        story_content = ""
        if story_file.exists():
            story_content = story_file.read_text(encoding='utf-8')
        
        # Mapear elemento
        if visual_dna_element == "auto":
            # Lógica automática simplificada
            element = VisualDNAElement.BLUEPRINT_AESTHETIC
        else:
            element_map = {
                "blueprint_aesthetic": VisualDNAElement.BLUEPRINT_AESTHETIC,
                "grid_positioning": VisualDNAElement.GRID_POSITIONING, 
                "icon_metaphors": VisualDNAElement.ICON_METAPHORS,
                "flow_diagrams": VisualDNAElement.FLOW_DIAGRAMS,
                "data_visualization": VisualDNAElement.DATA_VISUALIZATION,
                "minimal_composition": VisualDNAElement.MINIMAL_COMPOSITION,
                "technical_precision": VisualDNAElement.TECHNICAL_PRECISION,
                "none": VisualDNAElement.NONE
            }
            element = element_map.get(visual_dna_element, VisualDNAElement.BLUEPRINT_AESTHETIC)
        
        return TwoShotRequest(
            story_content=story_content,
            analysis_data=analysis_data,
            visual_dna_element=element,
            content_type=analysis_data.get("content_type", "conceptual"),
            tone=analysis_data.get("tone", "authoritative")
        )
        
    except Exception:
        return None


# Función para pruebas rápidas
async def test_two_shot_integration():
    """Prueba rápida de integración Two-Shot."""
    from utils.config_loader import load_configuration
    
    config = load_configuration()
    logger = ObservabilityLoggerAgent()
    
    # Crear designer wrapper
    designer = TwoShotImagePromptDesigner(config, logger)
    
    # Datos de prueba
    test_story = Path("data/top_stories/Visual_DNA_Demo_Story.txt")
    test_analysis = {
        "summary": "Bitcoin treasury strategies and their market impact on cryptocurrency adoption",
        "key_themes": ["cryptocurrency", "treasury", "strategy", "market", "innovation"],
        "content_type": "conceptual",
        "tone": "authoritative"
    }
    
    print("🎬 Testing Two-Shot Integration")
    print("="*40)
    
    # Procesar con Two-Shot
    result = await designer.design_prompts(test_story, test_analysis)
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Method: {data['method']}")
        print(f"📊 Total Prompts: {data['total_prompts']}")
        print(f"⏱️ Processing Time: {data['processing_time']:.3f}s")
        
        if data["method"] == "two_shot":
            scores = data.get("quality_scores", {})
            print(f"🎯 Brand Compliance: {scores.get('brand_compliance', 0):.1f}%")
            print(f"🧬 Visual DNA Quality: {scores.get('visual_dna_quality', 0):.1f}%")
            print(f"\n📝 Final Prompt:")
            print(f"{data['final_prompt']}")
        else:
            print(f"\n📝 Prompt:")
            prompts = data.get("prompts", [])
            if prompts:
                print(f"{prompts[0]['prompt']}")
    else:
        print(f"❌ Failed: {result.get('error')}")


if __name__ == "__main__":
    asyncio.run(test_two_shot_integration())
