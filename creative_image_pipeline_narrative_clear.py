#!/usr/bin/env python3
"""
CREATIVE IMAGE PIPELINE - NARRATIVE CLEAR
=========================================
Every image tells a story that anyone can understand.

CORE PRINCIPLE: "SHOW THE STORY, DON'T HIDE IT"
Each image must visually answer:
1. WHO? - Recognizable actor (big/small, strong/weak)
2. WHAT DO THEY DO? - Clear action (falls, rises, breaks, builds)
3. WITH WHAT RESULT? - Visible consequence

NARRATIVE STRUCTURE: Literal Visual Metaphors with Story Context
"""

import asyncio
import json
import openai
import time
from pathlib import Path
from typing import Dict, Any, List
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class StoryNarrativeAgent:
    """Stage 1: Extract WHO/WHAT/RESULT from news for clear narrative."""
    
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
    
    async def extract_narrative_elements(self, story_content: str, story_title: str) -> Dict[str, str]:
        """Extract WHO/WHAT/RESULT narrative elements that anyone can understand."""
        
        clean_content = self._remove_bibliography(story_content)
        
        print(f"📋 STAGE 1: STORY NARRATIVE EXTRACTION")
        print("=" * 60)
        print(f"📰 TITLE: {story_title}")
        print(f"📄 CONTENT: {len(clean_content)} chars")
        print("=" * 60)
        print()
        
        prompt = f"""
        Extract the clear narrative elements from this news story that anyone can understand.

        NEWS STORY:
        TITLE: {story_title}
        CONTENT: {clean_content}

        TASK: Answer these three fundamental questions:

        1. WHO? (The main actor/entity)
        - Is it a big company, small startup, government, individual?
        - What's their role/power level?
        - What makes them recognizable?

        2. WHAT DO THEY DO? (The main action)
        - Are they losing something (falling, breaking, declining)?
        - Are they gaining something (growing, rising, acquiring)?
        - Are they fighting/competing with someone?
        - Are they being controlled/regulated?
        - Are they innovating/disrupting?

        3. WITH WHAT RESULT? (The visible consequence)
        - Does something break/collapse?
        - Does something grow/multiply?
        - Does something change hands?
        - Does someone win/lose?

        VISUAL ACTOR LIBRARY:
        - Big Company → Large building/tower
        - Small Company/Startup → Small rocket/plant growing
        - Government → Large hand/authority figure
        - Users/People → Small figures/crowds
        - Money/Value → Coins/currency flowing
        - Market → Central object being fought over
        - Technology → Glowing/electronic elements

        ACTION LIBRARY:
        - Losing value → Falling, cracking, breaking apart
        - Gaining value → Rising, growing, being fed energy
        - Being regulated → Being caged, blocked, controlled
        - Competing → Pulling, fighting, racing
        - Innovating → Breaking through barriers, emerging

        OUTPUT FORMAT:
        quien: [Main actor - be specific about size/power/type]
        que_hace: [Specific action with clear direction/movement]
        resultado: [Visible consequence that shows success/failure]
        contexto_narrativo: [Who else is involved and how they relate]

        Make it clear enough that a child could understand the story.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a narrative clarity specialist who extracts simple, visual stories from complex news. You focus on WHO does WHAT with WHAT RESULT, making stories clear to anyone."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.3
        )
        
        analysis = response.choices[0].message.content.strip()
        
        # Parse the response
        narrative_elements = {
            'quien': '',
            'que_hace': '',
            'resultado': '',
            'contexto_narrativo': ''
        }
        
        lines = analysis.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            for key in narrative_elements.keys():
                if f"{key}:" in line.lower():
                    if ':' in line:
                        value = line.split(':', 1)[1].strip()
                        narrative_elements[key] = value
                        break
        
        # Save response
        self.responses.append({
            "stage": "Story_Narrative_Extraction",
            "story_title": story_title,
            "analysis": analysis,
            "narrative_elements": narrative_elements,
            "input_content_length": len(clean_content),
            "timestamp": time.time()
        })
        
        print(f"🎭 NARRATIVE ELEMENTS:")
        print(f"   Quién: {narrative_elements.get('quien', 'N/A')}")
        print(f"   Qué Hace: {narrative_elements.get('que_hace', 'N/A')}")
        print(f"   Resultado: {narrative_elements.get('resultado', 'N/A')}")
        print(f"   Contexto: {narrative_elements.get('contexto_narrativo', 'N/A')}")
        print()
        
        return narrative_elements


class VisualStoryAgent:
    """Stage 2: Create literal visual metaphor that tells the story clearly."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    async def create_literal_visual_story(self, narrative_elements: Dict[str, str]) -> str:
        """Create a literal visual story that anyone can understand."""
        
        print(f"📋 STAGE 2: LITERAL VISUAL STORY")
        print("=" * 60)
        print(f"🎭 INPUT: {narrative_elements}")
        print("=" * 60)
        print()
        
        prompt = f"""
        Transform these narrative elements into a literal visual story that clearly shows what's happening.

        NARRATIVE ELEMENTS:
        - Quién: {narrative_elements.get('quien', '')}
        - Qué Hace: {narrative_elements.get('que_hace', '')}
        - Resultado: {narrative_elements.get('resultado', '')}
        - Contexto: {narrative_elements.get('contexto_narrativo', '')}

        LITERAL VISUAL DICTIONARY:
        - Large Company → Large building/tower monument
        - Small Startup → Small rocket or growing plant
        - Government → Large authoritative hand
        - Losing value → Building cracking/falling + coins falling
        - Gaining investment → Rocket being fed energy streams
        - Being regulated → Hand placing cage/barriers around object
        - Competition → Two forces pulling same object from opposite sides
        - Innovation → Object breaking through barrier/ceiling
        - Acquisition → Large form absorbing/encompassing smaller form

        STORY REQUIREMENTS:
        1. Main subject must be clearly identifiable (building, rocket, hand, etc.)
        2. Action must be obvious (falling, rising, being caged, being pulled, etc.)
        3. Context elements must support the story (other actors, environment)
        4. Result must be visible (success/failure, growth/decline)

        CREATE A SCENE WHERE:
        - The main actor is doing something specific
        - Other elements react appropriately
        - The outcome is visually obvious
        - A child could describe what's happening

        OUTPUT:
        historia_visual_literal: [Describe exactly what someone would see happening in the scene - who is doing what to whom, with what visible effect]

        Make it literal and story-driven, not abstract.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a visual storytelling specialist who creates literal, clear visual narratives. You make abstract business concepts into concrete, understandable visual stories that anyone can follow."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.5
        )
        
        story_response = response.choices[0].message.content.strip()
        
        # Extract the visual story
        historia_visual = ""
        if "historia_visual_literal:" in story_response.lower():
            historia_visual = story_response.split(':', 1)[1].strip()
        else:
            historia_visual = story_response.strip()
        
        # Save response
        self.responses.append({
            "stage": "Literal_Visual_Story",
            "input_narrative": narrative_elements,
            "story_response": story_response,
            "historia_visual_literal": historia_visual,
            "timestamp": time.time()
        })
        
        print(f"📖 HISTORIA VISUAL LITERAL:")
        print(f"   {historia_visual}")
        print()
        
        return historia_visual


class NarrativePromptAgent:
    """Stage 3: Generate narrative-driven prompts with clear story structure."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        # Import banned words filter
        from domains.validation.banned_words_filter import BannedWordsFilter
        self.banned_words_filter = BannedWordsFilter()
    
    async def create_narrative_prompt(self, historia_visual: str, narrative_elements: Dict[str, str]) -> str:
        """Create narrative-driven prompt with clear story structure."""
        
        print(f"📋 STAGE 3: NARRATIVE PROMPT GENERATION")
        print("=" * 60)
        print(f"📖 INPUT STORY: {historia_visual[:100]}...")
        print("=" * 60)
        print()
        
        prompt = f"""
        Create a narrative-driven image prompt that tells a clear story visually.

        VISUAL STORY: {historia_visual}
        
        NARRATIVE CONTEXT:
        - Who: {narrative_elements.get('quien', '')}
        - Action: {narrative_elements.get('que_hace', '')}
        - Result: {narrative_elements.get('resultado', '')}

        NARRATIVE PROMPT STRUCTURE:
        Vector illustration of [CLEAR SUBJECT] [SPECIFIC ACTION],
        [NARRATIVE DETAILS that reinforce the story],
        [CONTEXT ELEMENTS that show scale/relationship],
        [VISIBLE CONSEQUENCE/RESULT],
        against [dark background] background,
        [editorial geometric style]

        STORY-DRIVEN REQUIREMENTS:
        1. CLEAR SUBJECT: Use recognizable forms (building, rocket, hand, figure)
        2. SPECIFIC ACTION: Use verbs that show movement/change (falling, rising, breaking, pulling)
        3. NARRATIVE DETAILS: Add elements that reinforce WHO and WHAT (coins falling, energy streams, cracks, etc.)
        4. CONTEXT: Show other actors/elements that make the story complete
        5. VISIBLE RESULT: Show the outcome (success/failure, growth/decline)

        VISUAL STORYTELLING ELEMENTS:
        - Size shows importance (larger = more powerful)
        - Direction shows success/failure (up = good, down = bad)
        - Interaction shows relationship (pulling, pushing, feeding, blocking)
        - Damage/growth shows result (cracks = failure, expansion = success)

        STYLE REQUIREMENTS:
        - Editorial geometric style
        - Dark background for drama
        - High contrast colors
        - Clear outlines
        - No 3D effects or gradients
        - Maximum 850 characters

        OUTPUT:
        prompt_narrativo: [Complete narrative prompt that tells the visual story clearly]

        Make it story-driven with clear cause and effect.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a narrative prompt specialist who creates image prompts that tell clear visual stories. You focus on making business news into understandable visual narratives with clear cause and effect."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=250,
            temperature=0.4
        )
        
        prompt_response = response.choices[0].message.content.strip()
        
        # Extract the narrative prompt
        final_prompt = ""
        if "prompt_narrativo:" in prompt_response.lower():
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
            "stage": "Narrative_Prompt_Generation",
            "input_story": historia_visual,
            "input_narrative": narrative_elements,
            "prompt_response": prompt_response,
            "prompt_narrativo": final_prompt,
            "prompt_length": len(final_prompt),
            "banned_words_filtered": violations if violations else None,
            "timestamp": time.time()
        })
        
        return final_prompt


class NarrativeClearPipeline:
    """Main pipeline with narrative-clear visual storytelling."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.narrative_agent = StoryNarrativeAgent(self.config)
        self.visual_agent = VisualStoryAgent(self.config)
        self.prompt_agent = NarrativePromptAgent(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_narrative_clear")
    
    async def process_story(self, story_file: Path) -> Dict[str, Any]:
        """Process story through narrative-clear pipeline."""
        
        print(f"📰 NARRATIVE CLEAR PIPELINE")
        print(f"🎯 Processing: {story_file.name}")
        print("=" * 80)
        print("📖 CORE PRINCIPLE: SHOW THE STORY, DON'T HIDE IT")
        print("   1. WHO? - Recognizable actor")
        print("   2. WHAT DO THEY DO? - Clear action")
        print("   3. WITH WHAT RESULT? - Visible consequence")
        print("=" * 80)
        print()
        
        # Read story
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Story length: {len(story_content)} characters")
        print()
        
        # Stage 1: Extract Narrative Elements
        narrative_elements = await self.narrative_agent.extract_narrative_elements(story_content, story_title)
        
        # Stage 2: Create Literal Visual Story
        historia_visual = await self.visual_agent.create_literal_visual_story(narrative_elements)
        
        # Stage 3: Generate Narrative Prompt
        final_prompt = await self.prompt_agent.create_narrative_prompt(historia_visual, narrative_elements)
        
        # Create structured output following the narrative clear format
        structured_output = {
            # News Analysis
            "noticia": story_title,
            "quien": narrative_elements.get('quien', ''),
            "que_hace": narrative_elements.get('que_hace', ''),
            "resultado": narrative_elements.get('resultado', ''),
            "contexto_narrativo": narrative_elements.get('contexto_narrativo', ''),
            
            # Visual Story
            "historia_visual_literal": historia_visual,
            
            # Final Prompt
            "prompt_narrativo": final_prompt,
            
            # Narrative Clarity Test
            "test_claridad_narrativa": {
                "explica_a_nino": f"Un {narrative_elements.get('quien', 'alguien')} está {narrative_elements.get('que_hace', 'haciendo algo')} y como resultado {narrative_elements.get('resultado', 'algo pasa')}",
                "elementos_reconocibles": bool(narrative_elements.get('quien', '')),
                "accion_obvia": bool(narrative_elements.get('que_hace', '')),
                "resultado_visible": bool(narrative_elements.get('resultado', '')),
                "narrativa_clara": bool(historia_visual and len(historia_visual) > 20)
            }
        }
        
        # Collect all responses
        all_responses = {
            "narrative_agent_responses": self.narrative_agent.responses,
            "visual_agent_responses": self.visual_agent.responses,
            "prompt_agent_responses": self.prompt_agent.responses
        }
        
        result = {
            "story_title": story_title,
            "structured_output": structured_output,
            "narrative_elements": narrative_elements,
            "historia_visual": historia_visual,
            "final_prompt": final_prompt,
            "agent_responses": all_responses
        }
        
        return result
    
    def save_responses(self, result: Dict[str, Any], output_file: str):
        """Save all agent responses to file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"💾 Responses saved to: {output_file}")
    
    def print_narrative_yaml(self, structured_output: Dict[str, Any]):
        """Print the narrative clear YAML output."""
        print()
        print("🎯 NARRATIVE CLEAR OUTPUT:")
        print("=" * 80)
        print("```yaml")
        print("# ANÁLISIS NARRATIVO")
        print(f"noticia: >\n  {structured_output['noticia']}")
        print()
        print(f"quien: >\n  {structured_output['quien']}")
        print()
        print(f"que_hace: >\n  {structured_output['que_hace']}")
        print()
        print(f"resultado: >\n  {structured_output['resultado']}")
        print()
        print(f"contexto_narrativo: >\n  {structured_output['contexto_narrativo']}")
        print()
        print("# HISTORIA VISUAL LITERAL")
        print(f"historia_visual_literal: >\n  {structured_output['historia_visual_literal']}")
        print()
        print("# PROMPT NARRATIVO")
        print(f"prompt_narrativo: >\n  {structured_output['prompt_narrativo']}")
        print()
        print("# TEST CLARIDAD NARRATIVA")
        test = structured_output['test_claridad_narrativa']
        print(f"explica_a_nino: >\n  {test['explica_a_nino']}")
        print()
        for check, passed in test.items():
            if check != 'explica_a_nino':
                status = "✅" if passed else "❌"
                print(f"{check}: {status}")
        print("```")
        print("=" * 80)


async def run_narrative_clear_test():
    """Run narrative clear pipeline test."""
    
    print("CREATIVE IMAGE PIPELINE - NARRATIVE CLEAR")
    print("=" * 50)
    print("📖 Every Image Tells a Story Anyone Can Understand")
    print("🎭 Literal Visual Metaphors with Clear Narratives")
    print("👶 Child-Friendly Story Clarity")
    print("=" * 50)
    print()
    
    # Initialize pipeline
    pipeline = NarrativeClearPipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print()
    
    # Process story through narrative clear pipeline
    result = await pipeline.process_story(story_file)
    
    # Display narrative clear YAML output
    pipeline.print_narrative_yaml(result["structured_output"])
    
    # Save responses
    output_file = f"narrative_clear_test_{int(time.time())}.json"
    pipeline.save_responses(result, output_file)
    
    # Generate standardized agent responses JSON
    agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
        story_title=result["story_title"],
        agent_responses=result["agent_responses"],
        additional_data={
            "story_processing": result,
            "structured_output": result["structured_output"],
            "methodology": {
                "approach": "Narrative Clear Visual Storytelling",
                "core_principle": "Show the Story, Don't Hide It",
                "clarity_test": "Explainable to a child in one sentence"
            },
            "narrative_analysis": result["narrative_elements"],
            "visual_story": result["historia_visual"],
            "final_prompt": result["final_prompt"],
            "processing_metrics": {
                "narrative_elements_count": len([v for v in result["narrative_elements"].values() if v]),
                "visual_story_length": len(result["historia_visual"]),
                "final_prompt_length": len(result["final_prompt"]),
                "clarity_tests_passed": sum(1 for v in result["structured_output"]["test_claridad_narrativa"].values() if isinstance(v, bool) and v)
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
    print("🚀 GENERATING NARRATIVE CLEAR IMAGE...")
    print("=" * 60)
    
    try:
        from reve_ai_generator import ReveAIImageGenerator
        
        # Initialize generator
        reve_generator = ReveAIImageGenerator()
        
        # Generate images with the narrative prompt
        print(f"📝 Using narrative-driven prompt:")
        print(f"    {result['final_prompt'][:100]}...")
        print(f"🎯 Prompt length: {len(result['final_prompt'])} characters")
        print()
        print("📖 Visual story being generated:")
        print(f"    {result['historia_visual'][:150]}...")
        print()
        print("🖼️ Starting image generation...")
        
        # Generate the image
        generation_result = await reve_generator.generate_image(result['final_prompt'])
        
        if generation_result and generation_result.success:
            print("✅ Narrative clear image generation completed!")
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
                        "approach": "Narrative Clear Visual Storytelling",
                        "core_principle": "Show the Story, Don't Hide It",
                        "clarity_test": "Explainable to a child in one sentence"
                    },
                    "narrative_analysis": result["narrative_elements"],
                    "visual_story": result["historia_visual"],
                    "final_prompt": result["final_prompt"],
                    "processing_metrics": {
                        "narrative_elements_count": len([v for v in result["narrative_elements"].values() if v]),
                        "visual_story_length": len(result["historia_visual"]),
                        "final_prompt_length": len(result["final_prompt"]),
                        "clarity_tests_passed": sum(1 for v in result["structured_output"]["test_claridad_narrativa"].values() if isinstance(v, bool) and v)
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
            agent_responses_filename = "agent_responses_creative_image_pipeline_narrative_clear.json"
            with open(agent_responses_filename, 'w', encoding='utf-8') as f:
                json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
            print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
            
        else:
            print("❌ Image generation failed")
    
    except ImportError:
        print("⚠️ Reve AI generator not available, showing narrative prompt only:")
        print(f"📝 Final narrative prompt: {result['final_prompt']}")
    except Exception as e:
        print(f"❌ Error during image generation: {e}")
    
    # Generate comprehensive documentation
    documentation_content = f"""# Narrative Clear Creative Pipeline Documentation

## Every Image Tells a Story Anyone Can Understand

### Core Principle: "SHOW THE STORY, DON'T HIDE IT"
Each image must visually answer:
1. **WHO?** - Recognizable actor (big/small, strong/weak)
2. **WHAT DO THEY DO?** - Clear action (falls, rises, breaks, builds)
3. **WITH WHAT RESULT?** - Visible consequence

### Problem Solved
Previous images failed because:
- Too abstract without context
- Don't tell a clear story
- Geometric shapes don't communicate
- Missing narrative structure

## Processing Results

### Narrative Analysis
- **Story**: {result['structured_output']['noticia']}
- **Who**: {result['structured_output']['quien']}
- **What They Do**: {result['structured_output']['que_hace']}
- **Result**: {result['structured_output']['resultado']}
- **Context**: {result['structured_output']['contexto_narrativo']}

### Literal Visual Story
**Visual Narrative**: {result['structured_output']['historia_visual_literal']}

### Final Narrative Prompt
```
{result['structured_output']['prompt_narrativo']}
```

**Prompt Length**: {len(result['final_prompt'])}/850 characters

## Narrative Clarity Test Results
- **Child Explanation**: {result['structured_output']['test_claridad_narrativa']['explica_a_nino']}
- **Recognizable Elements**: {'✅ PASSED' if result['structured_output']['test_claridad_narrativa']['elementos_reconocibles'] else '❌ FAILED'}
- **Obvious Action**: {'✅ PASSED' if result['structured_output']['test_claridad_narrativa']['accion_obvia'] else '❌ FAILED'}
- **Visible Result**: {'✅ PASSED' if result['structured_output']['test_claridad_narrativa']['resultado_visible'] else '❌ FAILED'}
- **Clear Narrative**: {'✅ PASSED' if result['structured_output']['test_claridad_narrativa']['narrativa_clara'] else '❌ FAILED'}

## Methodology Details

### Stage 1: Story Narrative Extraction
- **Input**: Complex news story
- **Process**: Extract WHO/WHAT/RESULT elements
- **Output**: Clear narrative components
- **Goal**: Make business concepts understandable to anyone

### Stage 2: Literal Visual Story
- **Input**: Narrative elements from Stage 1
- **Process**: Create literal visual metaphor
- **Output**: Scene description with clear cause/effect
- **Goal**: Visual story that shows what's happening

### Stage 3: Narrative Prompt Generation
- **Input**: Literal visual story
- **Process**: Structure into effective image prompt
- **Output**: Narrative-driven prompt under 850 characters
- **Goal**: Generate images that tell clear stories

## Visual Dictionary Used

### Actors
- **Large Company** → Large building/tower monument
- **Small Startup** → Small rocket or growing plant
- **Government** → Large authoritative hand
- **Users/People** → Small figures/crowds
- **Money/Value** → Coins/currency flowing

### Actions
- **Losing value** → Falling, cracking, breaking apart
- **Gaining value** → Rising, growing, being fed energy
- **Being regulated** → Being caged, blocked, controlled
- **Competing** → Pulling, fighting, racing
- **Innovating** → Breaking through barriers, emerging

### Results
- **Success** → Growth, expansion, ascension
- **Failure** → Collapse, fragmentation, decline
- **Control** → Containment, restriction, limitation
- **Competition** → Tension, conflict, division

## Story Structure Applied
Each image follows clear narrative structure:
1. **Setup**: Who is the main actor?
2. **Action**: What are they doing?
3. **Context**: Who else is involved?
4. **Result**: What happens as a consequence?

## Success Criteria
✅ **Golden Rule**: If you can't explain the image to a child in one sentence, the narrative isn't clear enough.

Examples of clear narratives:
- "A big building is falling down and losing money"
- "A small rocket is being powered by lots of energy"
- "A big hand is putting a cage around something bright"

## Processing Metrics
- **Narrative Elements**: {len([v for v in result['narrative_elements'].values() if v])} components extracted
- **Visual Story Length**: {len(result['historia_visual'])} characters
- **Final Prompt Length**: {len(result['final_prompt'])}/850 characters
- **Clarity Tests Passed**: {sum(1 for v in result['structured_output']['test_claridad_narrativa'].values() if isinstance(v, bool) and v)}/4

## Output Files Generated
- **Agent Responses JSON**: {agent_responses_filename}
- **Processing Log**: {output_file}
- **Generated Images**: downloaded-images/ folder

---

**Core Success**: Every image tells a story that's **OBVIOUS**, not hidden in abstraction. The narrative is clear enough for anyone to understand what's happening and why it matters.
"""
    
    # Save documentation
    documentation_filename = "documentation_creative_image_pipeline_narrative_clear.md"
    with open(documentation_filename, 'w', encoding='utf-8') as f:
        f.write(documentation_content)
    print(f"📋 Comprehensive documentation saved: {documentation_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(run_narrative_clear_test())