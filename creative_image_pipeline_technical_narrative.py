#!/usr/bin/env python3
"""
CREATIVE IMAGE PIPELINE - TECHNICAL NARRATIVE
=============================================
Clear narratives with precise technical execution specifications.

CORE PRINCIPLE: "CLEAR STORY + PRECISE EXECUTION"
- Narrative clarity: WHO does WHAT with WHAT RESULT
- Technical precision: Exact positioning, colors, composition
- No ambiguity: Every element specifically described

TECHNICAL FORMAT STRUCTURE:
[Art Style] depicting [narrative concept], featuring [specific element 1] positioned [exact location] 
[doing specific action], [element 2] positioned [exact location] [specific state/action]. 
[Additional narrative elements with precise placement]. The composition uses [specific framing] 
with [lighting type], and a [color palette] that [contrast description]. [Style specifications] 
with [technical details] characteristic of [art category].
"""

import asyncio
import json
import openai
import time
from pathlib import Path
from typing import Dict, Any, List
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class TechnicalNarrativeAgent:
    """Stage 1: Extract narrative with technical positioning requirements."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    def _remove_bibliography(self, content: str) -> str:
        """Remove bibliography section and everything after it."""
        bibliography_markers = [
            "### Bibliography", "## Bibliography", "# Bibliography",
            "### References", "## References", "# References", 
            "### Sources", "## Sources", "# Sources"
        ]
        
        content_lower = content.lower()
        earliest_index = len(content)
        
        for marker in bibliography_markers:
            index = content_lower.find(marker.lower())
            if index != -1 and index < earliest_index:
                earliest_index = index
        
        if earliest_index < len(content):
            clean_content = content[:earliest_index].strip()
            print(f"📚 Removed bibliography section ({len(content) - len(clean_content)} characters)")
            return clean_content
        
        return content
    
    async def extract_technical_narrative(self, story_content: str, story_title: str) -> Dict[str, str]:
        """Extract narrative with specific technical positioning requirements."""
        
        clean_content = self._remove_bibliography(story_content)
        
        print(f"📋 STAGE 1: TECHNICAL NARRATIVE EXTRACTION")
        print("=" * 60)
        print(f"📰 TITLE: {story_title}")
        print(f"📄 CONTENT: {len(clean_content)} chars")
        print("=" * 60)
        print()
        
        prompt = f"""
        Extract narrative elements with precise technical positioning requirements for illustration.

        NEWS STORY:
        TITLE: {story_title}
        CONTENT: {clean_content}

        TASK: Define the narrative with exact positioning and technical specifications.

        NARRATIVE STRUCTURE:
        1. MAIN SUBJECT (WHO): What's the primary actor and where should it be positioned?
        2. PRIMARY ACTION (WHAT): What specific action with exact visual execution?
        3. SUPPORTING ELEMENTS: What other elements and their precise locations?
        4. RESULT/CONSEQUENCE: How to show the outcome with specific visual cues?

        POSITIONING REQUIREMENTS:
        - Use specific locations: "left side", "upper right corner", "centered", "bottom portion"
        - Define exact relationships: "positioned next to", "extending from", "floating above"
        - Specify visual states: "grasping", "flowing around", "emerging from", "transforming into"

        VISUAL ELEMENT LIBRARY WITH POSITIONING:
        - Large Company → "large geometric building positioned in center background"
        - Small Company → "small rocket shape positioned in lower left corner"
        - Government → "large hand extending from upper right corner"
        - Money/Investment → "glowing coins flowing in curved ribbons"
        - Market/Users → "small figures scattered around base"
        - Technology → "geometric device positioned next to main subject"
        - Crisis/Loss → "cracks spreading through structure" + "particles falling downward"

        OUTPUT FORMAT:
        elemento_principal: [Main subject with exact positioning]
        accion_especifica: [Precise action with visual execution details]
        elementos_apoyo: [Supporting elements with specific locations]
        resultado_visual: [How outcome is shown with exact specifications]
        contexto_tecnico: [Overall scene composition and relationships]

        Be extremely specific about positioning and visual execution.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a technical illustration specialist who defines precise positioning and execution requirements for narrative images. You provide exact specifications without ambiguity."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=350,
            temperature=0.3
        )
        
        analysis = response.choices[0].message.content.strip()
        
        # Parse the response
        technical_elements = {
            'elemento_principal': '',
            'accion_especifica': '',
            'elementos_apoyo': '',
            'resultado_visual': '',
            'contexto_tecnico': ''
        }
        
        lines = analysis.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            for key in technical_elements.keys():
                if f"{key}:" in line.lower():
                    if ':' in line:
                        value = line.split(':', 1)[1].strip()
                        technical_elements[key] = value
                        break
        
        # Save response
        self.responses.append({
            "stage": "Technical_Narrative_Extraction",
            "story_title": story_title,
            "analysis": analysis,
            "technical_elements": technical_elements,
            "input_content_length": len(clean_content),
            "timestamp": time.time()
        })
        
        print(f"🎯 TECHNICAL NARRATIVE:")
        print(f"   Elemento Principal: {technical_elements.get('elemento_principal', 'N/A')}")
        print(f"   Acción Específica: {technical_elements.get('accion_especifica', 'N/A')}")
        print(f"   Elementos Apoyo: {technical_elements.get('elementos_apoyo', 'N/A')}")
        print(f"   Resultado Visual: {technical_elements.get('resultado_visual', 'N/A')}")
        print(f"   Contexto Técnico: {technical_elements.get('contexto_tecnico', 'N/A')}")
        print()
        
        return technical_elements


class PrecisionPromptAgent:
    """Stage 2: Generate prompts with exact technical specifications following proven format."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        # Import banned words filter
        from domains.validation.banned_words_filter import BannedWordsFilter
        self.banned_words_filter = BannedWordsFilter()
    
    async def create_precision_prompt(self, technical_elements: Dict[str, str]) -> str:
        """Create prompt with exact technical specifications following proven format."""
        
        print(f"📋 STAGE 2: PRECISION PROMPT GENERATION")
        print("=" * 60)
        print(f"🎯 INPUT: {technical_elements}")
        print("=" * 60)
        print()
        
        prompt = f"""
        Create a technically precise prompt following the proven successful format structure.

        TECHNICAL NARRATIVE ELEMENTS:
        - Elemento Principal: {technical_elements.get('elemento_principal', '')}
        - Acción Específica: {technical_elements.get('accion_especifica', '')}
        - Elementos Apoyo: {technical_elements.get('elementos_apoyo', '')}
        - Resultado Visual: {technical_elements.get('resultado_visual', '')}
        - Contexto Técnico: {technical_elements.get('contexto_tecnico', '')}

        PROVEN FORMAT STRUCTURE (EXACT):
        A [digital art illustration/minimalist graphic design illustration] depicting [narrative concept], 
        featuring [specific element 1] positioned [exact location] [doing specific action], [element 2] 
        positioned [exact location] [specific state/action]. [Additional narrative elements with precise placement]. 
        The composition uses [medium shot framing/centered composition] with [artificial even lighting/balanced composition], 
        and a [dominant color palette/mixed color palette] that [contrasts sharply/combines warm X with cool Y tones]. 
        The [3D rendered digital art style/vector-style artwork] employs [clean geometric shapes], [smooth gradients/flat color application], 
        and [minimalist design principles] characteristic of [contemporary fintech visualization/modern graphic design].

        TECHNICAL SPECIFICATIONS REQUIRED:
        1. ART STYLE: "A [digital art/minimalist graphic design/vector] illustration"
        2. NARRATIVE CONCEPT: Clear business story being depicted
        3. SPECIFIC ELEMENTS: Each element with exact positioning
        4. PRECISE ACTIONS: Exact verbs describing what elements are doing
        5. COMPOSITION: "medium shot framing", "centered composition", etc.
        6. LIGHTING: "artificial even lighting", "high contrast", etc.
        7. COLOR PALETTE: Specific colors with contrast descriptions
        8. STYLE SPECS: "clean geometric shapes", "flat color application", etc.
        9. TECHNICAL DETAILS: "minimalist design principles", etc.
        10. ART CATEGORY: "contemporary fintech visualization", etc.

        POSITIONING VOCABULARY:
        - "positioned on the left side"
        - "extending from the upper right corner"
        - "centered within a medium shot composition"
        - "scattered around the base"
        - "floating against"
        - "positioned next to"

        ACTION VOCABULARY:
        - "grasping", "flowing in curved ribbons", "displaying"
        - "transforming into", "emerging from", "extending"
        - "creating dynamic movement", "suggesting dimensionality"

        COLOR SPECIFICATIONS (EXACT):
        - "against a solid dark charcoal gray background"
        - "dominant orange color palette that contrasts sharply with the gray elements"
        - "mixed color palette combining warm orange with cool gray and brown tones"
        - "high contrast emphasis"
        - "utilizing a mixed color palette"
        - "provides high contrast emphasis"

        COMPOSITION SPECIFICATIONS (REQUIRED):
        - "The composition uses medium shot framing"
        - "centered within a medium shot composition"
        - "with centrally balanced elements"
        - "artificial even lighting"
        - "balanced composition"

        STYLE SPECIFICATIONS (EXACT):
        - "The 3D rendered digital art style employs"
        - "The vector-style artwork employs"
        - "clean geometric shapes"
        - "smooth gradients" OR "flat color application"
        - "minimalist design principles"
        - "characteristic of contemporary fintech visualization"
        - "Digital vector illustration with flat colors and clean geometric shapes"

        STYLE REQUIREMENTS:
        - Must be under 850 characters
        - Every element must have exact positioning
        - No ambiguous descriptions
        - Follow proven format structure exactly

        OUTPUT:
        prompt_tecnico_preciso: [Complete technical prompt following exact format]

        Make it technically precise without any ambiguity.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a precision prompt engineer who creates technically exact image generation prompts. You follow proven formats exactly and eliminate all ambiguity through precise specifications."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.2
        )
        
        prompt_response = response.choices[0].message.content.strip()
        
        # Extract the technical prompt
        final_prompt = ""
        if "prompt_tecnico_preciso:" in prompt_response.lower():
            final_prompt = prompt_response.split(':', 1)[1].strip()
        else:
            final_prompt = prompt_response.strip()
        
        # Clean up the prompt
        final_prompt = final_prompt.replace('"', '').strip()
        
        # Filter banned words
        filtered_prompt, violations = self.banned_words_filter.filter_prompt(final_prompt)
        if violations:
            print(f"⚠️ Filtered banned words: {violations}")
        
        # Ensure under 850 characters for Reve AI
        if len(filtered_prompt) > 850:
            filtered_prompt = filtered_prompt[:847] + "..."
        
        print(f"🎯 Final prompt length: {len(filtered_prompt)}/850 characters")
        
        final_prompt = filtered_prompt
        
        # Save response
        self.responses.append({
            "stage": "Precision_Prompt_Generation",
            "input_technical": technical_elements,
            "prompt_response": prompt_response,
            "prompt_tecnico_preciso": final_prompt,
            "prompt_length": len(final_prompt),
            "banned_words_filtered": violations if violations else None,
            "timestamp": time.time()
        })
        
        return final_prompt


class TechnicalNarrativePipeline:
    """Main pipeline combining clear narratives with precise technical execution."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.narrative_agent = TechnicalNarrativeAgent(self.config)
        self.prompt_agent = PrecisionPromptAgent(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_technical_narrative")
    
    async def process_story(self, story_file: Path) -> Dict[str, Any]:
        """Process story through technical narrative pipeline."""
        
        print(f"📰 TECHNICAL NARRATIVE PIPELINE")
        print(f"🎯 Processing: {story_file.name}")
        print("=" * 80)
        print("🔧 CORE PRINCIPLE: CLEAR STORY + PRECISE EXECUTION")
        print("   ✓ Narrative clarity: WHO does WHAT with WHAT RESULT")
        print("   ✓ Technical precision: Exact positioning, colors, composition")
        print("   ✓ No ambiguity: Every element specifically described")
        print("=" * 80)
        print()
        
        # Read story
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Story length: {len(story_content)} characters")
        print()
        
        # Stage 1: Extract Technical Narrative
        technical_elements = await self.narrative_agent.extract_technical_narrative(story_content, story_title)
        
        # Stage 2: Generate Precision Prompt
        final_prompt = await self.prompt_agent.create_precision_prompt(technical_elements)
        
        # Create structured output following technical narrative format
        structured_output = {
            # Technical Narrative Analysis
            "noticia": story_title,
            "elemento_principal": technical_elements.get('elemento_principal', ''),
            "accion_especifica": technical_elements.get('accion_especifica', ''),
            "elementos_apoyo": technical_elements.get('elementos_apoyo', ''),
            "resultado_visual": technical_elements.get('resultado_visual', ''),
            "contexto_tecnico": technical_elements.get('contexto_tecnico', ''),
            
            # Technical Prompt
            "prompt_tecnico_preciso": final_prompt,
            
            # Technical Validation
            "validacion_tecnica": {
                "posicionamiento_exacto": bool(any(pos in final_prompt.lower() for pos in ['positioned', 'left side', 'right corner', 'center', 'upper', 'lower'])),
                "acciones_especificas": bool(any(action in final_prompt.lower() for action in ['grasping', 'flowing', 'extending', 'displaying', 'transforming', 'swapping'])),
                "especificaciones_color": bool(any(color in final_prompt.lower() for color in ['orange', 'gray', 'background', 'palette', 'dark charcoal'])),
                "composicion_especifica": bool(any(comp in final_prompt.lower() for comp in ['composition', 'framing', 'medium shot', 'centered', 'balanced'])),
                "iluminacion_definida": bool(any(light in final_prompt.lower() for light in ['lighting', 'artificial', 'even', 'contrast'])),
                "estilo_tecnico": bool(any(style in final_prompt.lower() for style in ['vector', 'digital art', 'minimalist', 'geometric', 'employs', 'characteristic'])),
                "formato_completo": len(final_prompt) > 400  # Ensure substantial detail
            }
        }
        
        # Collect all responses
        all_responses = {
            "narrative_agent_responses": self.narrative_agent.responses,
            "prompt_agent_responses": self.prompt_agent.responses
        }
        
        result = {
            "story_title": story_title,
            "structured_output": structured_output,
            "technical_elements": technical_elements,
            "final_prompt": final_prompt,
            "agent_responses": all_responses
        }
        
        return result
    
    def save_responses(self, result: Dict[str, Any], output_file: str):
        """Save all agent responses to file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"💾 Responses saved to: {output_file}")
    
    def print_technical_yaml(self, structured_output: Dict[str, Any]):
        """Print the technical narrative YAML output."""
        print()
        print("🎯 TECHNICAL NARRATIVE OUTPUT:")
        print("=" * 80)
        print("```yaml")
        print("# ANÁLISIS TÉCNICO NARRATIVO")
        print(f"noticia: >\n  {structured_output['noticia']}")
        print()
        print(f"elemento_principal: >\n  {structured_output['elemento_principal']}")
        print()
        print(f"accion_especifica: >\n  {structured_output['accion_especifica']}")
        print()
        print(f"elementos_apoyo: >\n  {structured_output['elementos_apoyo']}")
        print()
        print(f"resultado_visual: >\n  {structured_output['resultado_visual']}")
        print()
        print(f"contexto_tecnico: >\n  {structured_output['contexto_tecnico']}")
        print()
        print("# PROMPT TÉCNICO PRECISO")
        print(f"prompt_tecnico_preciso: >\n  {structured_output['prompt_tecnico_preciso']}")
        print()
        print("# VALIDACIÓN TÉCNICA")
        validation = structured_output['validacion_tecnica']
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"{check}: {status}")
        print("```")
        print("=" * 80)


async def run_technical_narrative_test():
    """Run technical narrative pipeline test."""
    
    print("CREATIVE IMAGE PIPELINE - TECHNICAL NARRATIVE")
    print("=" * 50)
    print("🔧 Clear Stories + Precise Technical Execution")
    print("📐 Exact Positioning & Composition Specifications")
    print("🎯 Zero Ambiguity in Visual Implementation")
    print("=" * 50)
    print()
    
    # Initialize pipeline
    pipeline = TechnicalNarrativePipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print()
    
    # Process story through technical narrative pipeline
    result = await pipeline.process_story(story_file)
    
    # Display technical narrative YAML output
    pipeline.print_technical_yaml(result["structured_output"])
    
    # Save responses
    output_file = f"technical_narrative_test_{int(time.time())}.json"
    pipeline.save_responses(result, output_file)
    
    # Generate standardized agent responses JSON
    agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
        story_title=result["story_title"],
        agent_responses=result["agent_responses"],
        additional_data={
            "story_processing": result,
            "structured_output": result["structured_output"],
            "methodology": {
                "approach": "Technical Narrative with Precision Execution",
                "core_principle": "Clear Story + Precise Execution",
                "format_structure": "Proven technical format with exact specifications"
            },
            "technical_analysis": result["technical_elements"],
            "final_prompt": result["final_prompt"],
            "processing_metrics": {
                "technical_elements_count": len([v for v in result["technical_elements"].values() if v]),
                "final_prompt_length": len(result["final_prompt"]),
                "technical_validations_passed": sum(result["structured_output"]["validacion_tecnica"].values())
            }
        }
    )
    
    # Save standardized agent responses JSON
    agent_responses_path = pipeline.output_formatter.save_json_output(
        agent_responses_json, 
        output_dir="."
    )
    print(f"📊 Agent responses JSON: {agent_responses_path}")
    
    # Auto-generate image with Reve AI
    print()
    print("🚀 GENERATING TECHNICAL NARRATIVE IMAGE...")
    print("=" * 60)
    
    try:
        from reve_ai_generator import ReveAIImageGenerator
        
        # Initialize generator
        reve_generator = ReveAIImageGenerator()
        
        # Generate images with the technical prompt
        print(f"📝 Using technical precision prompt:")
        print(f"    {result['final_prompt'][:100]}...")
        print(f"🎯 Prompt length: {len(result['final_prompt'])} characters")
        print()
        print("🔧 Technical specifications applied:")
        validation = result["structured_output"]["validacion_tecnica"]
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"    {check}: {status}")
        print()
        print("🖼️ Starting image generation...")
        
        # Generate the image
        generation_result = await reve_generator.generate_image(result['final_prompt'])
        
        if generation_result and generation_result.success:
            print("✅ Technical narrative image generation completed!")
            print(f"🎨 Images saved to: downloaded-images/")
            
            # Update agent responses JSON with image information
            agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
                story_title=result["story_title"],
                agent_responses=result["agent_responses"],
                generation_result=generation_result,
                additional_data={
                    "story_processing": result,
                    "structured_output": result["structured_output"],
                    "methodology": {
                        "approach": "Technical Narrative with Precision Execution",
                        "core_principle": "Clear Story + Precise Execution",
                        "format_structure": "Proven technical format with exact specifications"
                    },
                    "technical_analysis": result["technical_elements"],
                    "final_prompt": result["final_prompt"],
                    "processing_metrics": {
                        "technical_elements_count": len([v for v in result["technical_elements"].values() if v]),
                        "final_prompt_length": len(result["final_prompt"]),
                        "technical_validations_passed": sum(result["structured_output"]["validacion_tecnica"].values())
                    },
                    "image_generation": {
                        "success": True,
                        "image_count": len(generation_result.images) if generation_result.images else 0,
                        "image_paths": [img.local_path for img in generation_result.images] if generation_result.images else []
                    }
                }
            )
            
            # Save updated JSON with image information
            pipeline.output_formatter.save_json_output(
                agent_responses_json, 
                output_dir="."
            )
            
            # ALSO save with standardized naming
            agent_responses_filename = "agent_responses_creative_image_pipeline_technical_narrative.json"
            with open(agent_responses_filename, 'w', encoding='utf-8') as f:
                json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
            print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
            
        else:
            print("❌ Image generation failed")
    
    except ImportError:
        print("⚠️ Reve AI generator not available, showing technical prompt only:")
        print(f"📝 Final technical prompt: {result['final_prompt']}")
    except Exception as e:
        print(f"❌ Error during image generation: {e}")
    
    # Generate comprehensive documentation
    documentation_content = f"""# Technical Narrative Creative Pipeline Documentation

## Clear Stories + Precise Technical Execution

### Core Principle: "CLEAR STORY + PRECISE EXECUTION"
- **Narrative clarity**: WHO does WHAT with WHAT RESULT
- **Technical precision**: Exact positioning, colors, composition
- **No ambiguity**: Every element specifically described

### Problem Solved
Previous prompts lacked technical precision:
- Ambiguous positioning
- Vague color specifications
- Unclear composition requirements
- Inconsistent format structure

## Processing Results

### Technical Narrative Analysis
- **Story**: {result['structured_output']['noticia']}
- **Main Element**: {result['structured_output']['elemento_principal']}
- **Specific Action**: {result['structured_output']['accion_especifica']}
- **Supporting Elements**: {result['structured_output']['elementos_apoyo']}
- **Visual Result**: {result['structured_output']['resultado_visual']}
- **Technical Context**: {result['structured_output']['contexto_tecnico']}

### Final Technical Prompt
```
{result['structured_output']['prompt_tecnico_preciso']}
```

**Prompt Length**: {len(result['final_prompt'])}/850 characters

## Technical Validation Results
{chr(10).join([f"- **{check.replace('_', ' ').title()}**: {'✅ PASSED' if passed else '❌ FAILED'}" for check, passed in result['structured_output']['validacion_tecnica'].items()])}

## Methodology Details

### Stage 1: Technical Narrative Extraction
- **Input**: Complex news story
- **Process**: Extract narrative with positioning requirements
- **Output**: Technical elements with exact specifications
- **Goal**: Define WHO/WHAT/RESULT with precise implementation

### Stage 2: Precision Prompt Generation
- **Input**: Technical narrative elements
- **Process**: Apply proven format structure
- **Output**: Technically precise prompt under 850 characters
- **Goal**: Zero ambiguity in visual execution

## Proven Format Structure Applied
```
[Art Style] depicting [narrative concept], featuring [specific element 1] positioned [exact location] 
[doing specific action], [element 2] positioned [exact location] [specific state/action]. 
[Additional narrative elements with precise placement]. The composition uses [specific framing] 
with [lighting type], and a [color palette] that [contrast description]. [Style specifications] 
with [technical details] characteristic of [art category].
```

## Technical Specifications Used

### Positioning Vocabulary
- "positioned on the left side"
- "extending from the upper right corner"
- "centered within a medium shot composition"
- "scattered around the base"
- "floating against"
- "positioned next to"

### Action Vocabulary
- "grasping", "flowing in curved ribbons", "displaying"
- "transforming into", "emerging from", "extending"
- "creating dynamic movement", "suggesting dimensionality"

### Color Specifications
- "solid dark charcoal gray background"
- "dominant orange color palette"
- "mixed color palette combining warm orange with cool gray tones"
- "high contrast emphasis"

### Style Requirements
- "clean geometric shapes"
- "flat color application"
- "minimalist design principles"
- "contemporary fintech visualization"

## Success Criteria
✅ **Technical Precision**: Every element has exact positioning
✅ **Format Consistency**: Follows proven successful structure
✅ **Narrative Clarity**: Clear WHO/WHAT/RESULT maintained
✅ **Zero Ambiguity**: No vague descriptions allowed

## Processing Metrics
- **Technical Elements**: {len([v for v in result['technical_elements'].values() if v])} components specified
- **Final Prompt Length**: {len(result['final_prompt'])}/850 characters
- **Technical Validations Passed**: {sum(result['structured_output']['validacion_tecnica'].values())}/5

## Output Files Generated
- **Agent Responses JSON**: {agent_responses_filename}
- **Processing Log**: {output_file}
- **Generated Images**: downloaded-images/ folder

---

**Core Achievement**: Narrative clarity maintained while achieving technical precision that eliminates execution ambiguity.
"""
    
    # Save documentation
    documentation_filename = "documentation_creative_image_pipeline_technical_narrative.md"
    with open(documentation_filename, 'w', encoding='utf-8') as f:
        f.write(documentation_content)
    print(f"📋 Comprehensive documentation saved: {documentation_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(run_technical_narrative_test())