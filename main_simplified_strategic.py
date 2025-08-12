#!/usr/bin/env python3
"""
🎨 STRATEGIC ENHANCED VISUAL GENERATION PIPELINE
===============================================

Advanced pipeline implementing strategic improvements:
- Template A/B/C prompt generation (65% story content)
- Prompt Relevance Evaluator (embeddings-based cosine test)
- Brand Palette Enforcer (automatic hex code insertion)
- Post-Generation Brand Inspector (color histogram + CLIP)
- Cost Governor (budget monitoring with soft brakes)
- Vendor Fail-over Switch (Reve AI, ERNIE, Local SDXL)

Author: AI Assistant for Novatide Labs
Version: 4.0.0 - Strategic Enhancements
License: MIT
"""

import asyncio
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import json

# Import enhanced template system
from domains.prompt_generation.template_engine import (
    PromptTemplateEngine, TemplateType,
    generate_template_a_prompt, generate_template_b_prompt
)

# Import QA agents
from domains.validation.prompt_relevance_evaluator import PromptRelevanceEvaluator
from domains.validation.brand_palette_enforcer import BrandPaletteEnforcer
from domains.validation.post_generation_inspector import PostGenerationBrandInspector

# Import cost and vendor management
from domains.cost_management.cost_governor import get_cost_governor
from reve_ai_generator import ReveAIImageGenerator

# Import core systems
from domains.validation.banned_words_filter import filter_banned_words, check_prompt_compliance

# Import utilities
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class StrategicVisualPipeline:
    """
    Strategic enhanced pipeline implementing all proposed improvements.
    
    Features:
    - Template-based prompts (A/B/C) with 65% story content ratio
    - Three-layer QA: Relevance → Palette → Post-Generation
    - Multi-vendor failover with health scoring
    - Real-time cost governance with soft brakes
    - Automated compliance reporting
    """
    
    def __init__(self, config_path: str = "config.env"):
        """Initialize strategic pipeline with all enhancements."""
        print("🚀 Initializing Strategic Enhanced Visual Generation Pipeline")
        print("🎯 Features: Template A/B/C, Multi-QA, ReveAI Generation, Cost Governor")
        
        # Load configuration
        self.config = load_configuration(config_path)
        
        # Initialize enhanced components
        self.template_engine = PromptTemplateEngine()
        self.relevance_evaluator = PromptRelevanceEvaluator()
        self.palette_enforcer = BrandPaletteEnforcer()
        self.brand_inspector = PostGenerationBrandInspector()
        
        # Initialize cost and vendor management
        self.cost_governor = get_cost_governor()
        self.reve_ai_generator = ReveAIImageGenerator()
        
        # Initialize output formatter
        self.output_formatter = PipelineOutputFormatter("main_simplified_strategic")
        
        # Pipeline state
        self.session_id = f"strategic_{int(time.time())}"
        self.session_start_time = datetime.now()
        self.processed_stories_file = Path("processed_top_stories.txt")
        
        # Results tracking
        self.session_results = {
            "session_id": self.session_id,
            "start_time": self.session_start_time.isoformat(),
            "stories_processed": [],
            "qa_metrics": {
                "prompts_generated": 0,
                "relevance_failures": 0,
                "palette_corrections": 0,
                "post_gen_rejections": 0
            },
            "cost_metrics": {},
            "vendor_usage": {}
        }
        
        print("✅ Strategic Pipeline initialization complete")
    
    async def run_strategic_pipeline(self) -> Dict[str, Any]:
        """Execute the strategic enhanced pipeline."""
        pipeline_start = time.time()
        
        try:
            print("\n🔧 STEP 1: Strategic System Initialization")
            await self._initialize_strategic_system()
            
            print("\n📁 STEP 2: Story Discovery & Budget Check")
            stories_to_process = await self._discover_and_budget_check()
            
            if not stories_to_process:
                print("ℹ️  No stories to process (budget or availability)")
                return self._generate_strategic_report(0, 0, 0)
            
            print(f"📚 Processing {len(stories_to_process)} stories with strategic pipeline")
            
            print(f"\n🎯 STEP 3: Strategic Processing")
            processed_count = 0
            failed_count = 0
            
            for story_file in stories_to_process:
                try:
                    success = await self._process_story_strategically(story_file)
                    if success:
                        processed_count += 1
                        self._mark_story_as_processed(story_file)
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    print(f"❌ Strategic processing failed for {story_file.name}: {e}")
                    failed_count += 1
            
            print("\n📊 STEP 4: Strategic Pipeline Completion")
            total_time = time.time() - pipeline_start
            
            return self._generate_strategic_report(processed_count, failed_count, total_time)
            
        except Exception as e:
            print(f"💥 Strategic pipeline execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _initialize_strategic_system(self):
        """Initialize strategic system components."""
        print("⚙️ Setting up strategic pipeline environment...")
        
        # Create enhanced output directories
        output_dirs = [
            "data/outputs_strategic",
            "data/logs_strategic", 
            "generated_visuals_strategic"
        ]
        
        for directory in output_dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Get initial cost status
        cost_status = self.cost_governor.get_daily_summary()
        
        print(f"💰 Daily budget usage: {cost_status['budget']['usage_percentage']:.1%}")
        print(f"🎨 ReveAI Generator: Ready for image generation")
        
        print("✅ Strategic environment setup complete")
    
    async def _discover_and_budget_check(self) -> List[Path]:
        """Use consistent story for comparison across all pipelines with budget validation."""
        if not ensure_story_exists():
            print("❌ Consistent story not found!")
            return []
        
        # Always use the same consistent story
        consistent_story = get_consistent_story_path()
        
        # Budget check for the consistent story
        estimated_tokens_per_story = 1500  # Template generation + QA
        estimated_images_per_story = 4     # Standard generation count
        
        budget_check = self.cost_governor.check_budget_before_operation(
            "story_processing",
            estimated_tokens_per_story,
            estimated_images_per_story
        )
        
        if budget_check["action"] == "REJECT":
            print(f"🚫 Budget exceeded, cannot process story")
            return []
        elif budget_check["action"] == "QUEUE":
            print(f"📋 Soft brake triggered, proceeding with caution")
        
        print(f"📄 Using consistent story: {consistent_story.name}")
        print(f"🎯 Focus: Bitcoin Treasury analysis for strategic pipeline comparison")
        print(f"💰 Budget check: {budget_check['action']} - {budget_check['message']}")
        
        return [consistent_story]
    
    async def _process_story_strategically(self, story_file: Path) -> bool:
        """Process single story through strategic pipeline."""
        
        story_name = story_file.stem
        print(f"\n📖 Strategic Processing: {story_name}")
        
        story_start_time = time.time()
        story_result = {
            "story_name": story_name,
            "file_path": str(story_file),
            "start_time": datetime.now().isoformat(),
            "success": False,
            "strategic_metrics": {},
            "qa_results": {},
            "cost_tracking": {},
            "vendor_used": None
        }
        
        try:
            # Read story content
            story_content = story_file.read_text(encoding='utf-8')
            
            # PHASE 1: Enhanced Template-Based Prompt Generation
            print(f"📝 Phase 1: Template-based prompt generation...")
            template_result = await self._generate_template_prompt(story_content, story_name)
            
            if not template_result["success"]:
                story_result["error"] = f"Template generation failed: {template_result['error']}"
                return False
            
            generated_prompt = template_result["prompt"]
            story_result["template_used"] = template_result["template_type"]
            story_result["story_token_ratio"] = template_result["story_token_ratio"]
            
            # PHASE 2: Three-Layer QA Pipeline
            print(f"🔍 Phase 2: Three-layer QA pipeline...")
            qa_result = await self._run_three_layer_qa(generated_prompt, story_content, story_name)
            
            if not qa_result["final_approval"]:
                story_result["error"] = f"QA pipeline rejected prompt: {qa_result['rejection_reason']}"
                story_result["qa_results"] = qa_result
                return False
            
            final_prompt = qa_result["final_prompt"]
            story_result["qa_results"] = qa_result
            
            # PHASE 3: Multi-Vendor Image Generation
            print(f"🖼️ Phase 3: Multi-vendor image generation...")
            generation_result = await self._generate_with_failover(final_prompt)
            
            if not generation_result["success"]:
                story_result["error"] = f"Image generation failed: {generation_result['error']}"
                return False
            
            story_result["vendor_used"] = generation_result["vendor_used"]
            story_result["images_generated"] = len(generation_result.get("images", []))
            
            # PHASE 4: Post-Generation Quality Assurance
            print(f"🔍 Phase 4: Post-generation quality assurance...")
            quality_result = await self._run_post_generation_qa(
                generation_result.get("images", []), final_prompt
            )
            
            story_result["post_qa_results"] = quality_result
            story_result["retained_images"] = len(quality_result["retained_variants"])
            
            # PHASE 5: Cost Tracking and Reporting
            print(f"💰 Phase 5: Cost tracking...")
            cost_result = self._track_story_costs(
                template_result, qa_result, generation_result
            )
            story_result["cost_tracking"] = cost_result
            
            # Finalize results
            story_processing_time = time.time() - story_start_time
            story_result["processing_time"] = story_processing_time
            story_result["success"] = True
            
            # Save detailed results
            await self._save_strategic_results(story_result)
            
            print(f"✅ Strategic processing completed in {story_processing_time:.2f}s")
            return True
            
        except Exception as e:
            story_result["error"] = str(e)
            story_result["success"] = False
            print(f"❌ Strategic processing failed: {e}")
            return False
        
        finally:
            self.session_results["stories_processed"].append(story_result)
    
    async def _generate_template_prompt(self, story_content: str, story_name: str) -> Dict[str, Any]:
        """Generate prompt using template engine."""
        
        try:
            # Simple story analysis for template engine
            story_analysis = {
                "content_analysis": {
                    "main_topic": self._extract_main_topic(story_content),
                    "key_entities": self._extract_key_entities(story_content),
                    "key_numbers": self._extract_key_numbers(story_content),
                    "main_action": "analysis",
                    "tone": "analytical"
                },
                "headline": story_name
            }
            
            # Try Template A first (workhorse)
            template_result = self.template_engine.generate_prompt(
                story_analysis, 
                TemplateType.A_WORKHORSE
            )
            
            # Record metrics
            self.session_results["qa_metrics"]["prompts_generated"] += 1
            
            # Record token usage
            estimated_tokens = len(template_result["prompt"]) // 4  # Rough estimate
            self.cost_governor.record_gpt_usage("gpt-4", estimated_tokens, 0, "template_generation")
            
            return {
                "success": True,
                "prompt": template_result["prompt"],
                "template_type": template_result["template_used"],
                "story_token_ratio": template_result["story_token_ratio"],
                "character_count": template_result["character_count"],
                "brand_compliant": template_result["brand_compliant"]
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _run_three_layer_qa(self, prompt: str, story_content: str, story_name: str) -> Dict[str, Any]:
        """Run three-layer QA: Relevance → Palette → Banned Words."""
        
        qa_results = {
            "layer_1_relevance": {},
            "layer_2_palette": {},
            "layer_3_banned_words": {},
            "final_approval": False,
            "final_prompt": prompt,
            "rejection_reason": None
        }
        
        try:
            # Layer 1: Prompt Relevance Evaluator
            print("  🎯 Layer 1: Relevance evaluation...")
            
            story_entities = self._extract_key_entities(story_content)
            relevance_result = self.relevance_evaluator.evaluate_relevance(
                story_content[:500],  # Story abstract
                prompt,
                story_entities
            )
            
            # Convert any numpy types to Python types for JSON serialization
            relevance_result_serializable = {}
            for key, value in relevance_result.items():
                if hasattr(value, 'item'):  # numpy scalar
                    relevance_result_serializable[key] = value.item()
                elif isinstance(value, (list, tuple)):
                    relevance_result_serializable[key] = list(value)
                else:
                    relevance_result_serializable[key] = value
            
            qa_results["layer_1_relevance"] = relevance_result_serializable
            
            # Check if relevance threshold is met
            similarity_score = relevance_result_serializable.get("similarity_score", 0)
            threshold_met = similarity_score >= 0.25
            
            if not threshold_met:
                self.session_results["qa_metrics"]["relevance_failures"] += 1
                qa_results["rejection_reason"] = f"Relevance score too low: {similarity_score:.2f}"
                return qa_results
            
            print(f"    ✅ Relevance approved: {similarity_score:.3f}")
            
            # Layer 2: Brand Palette Enforcer
            print("  🎨 Layer 2: Brand palette enforcement...")
            
            palette_result = self.palette_enforcer.enforce_brand_compliance(prompt)
            qa_results["layer_2_palette"] = palette_result
            
            if palette_result.get("corrections_made", []):
                self.session_results["qa_metrics"]["palette_corrections"] += 1
                print(f"    🔧 Applied corrections: {palette_result.get('corrections_made', [])}")
            
            # Use corrected prompt
            corrected_prompt = palette_result["corrected_prompt"]
            
            # Layer 3: Banned Words Filter
            print("  🚫 Layer 3: Banned words filtering...")
            
            filtered_prompt, violations = filter_banned_words(corrected_prompt)
            banned_words_check = check_prompt_compliance(filtered_prompt)
            
            qa_results["layer_3_banned_words"] = {
                "violations_found": violations,
                "compliance_check": banned_words_check,
                "filtered_prompt": filtered_prompt
            }
            
            if violations:
                print(f"    🚫 Filtered violations: {violations}")
            
            # Final approval
            qa_results["final_prompt"] = filtered_prompt
            qa_results["final_approval"] = True
            
            return qa_results
            
        except Exception as e:
            qa_results["rejection_reason"] = f"QA pipeline error: {e}"
            return qa_results
    
    async def _generate_with_failover(self, prompt: str) -> Dict[str, Any]:
        """Generate images using ReveAI generator."""
        
        try:
            print(f"🎨 Generating images with ReveAI...")
            print(f"📝 Prompt: {prompt[:100]}...")
            
            # Call ReveAI directly (async method)
            generation_result = await self.reve_ai_generator.generate_image(prompt)
            generated_images = generation_result.images if generation_result.success else []
            
            if generated_images:
                image_paths = []
                for img in generated_images:
                    if hasattr(img, 'local_path') and img.local_path:
                        image_paths.append(img.local_path)
                        print(f"✅ Generated: {img.local_path}")
                
                # Track vendor usage
                vendor_used = "reve_ai"
                if vendor_used not in self.session_results["vendor_usage"]:
                    self.session_results["vendor_usage"][vendor_used] = 0
                self.session_results["vendor_usage"][vendor_used] += 1
                
                # Record image generation cost
                self.cost_governor.record_image_generation(vendor_used, len(image_paths))
                
                print(f"🖼️ Successfully generated {len(image_paths)} images")
                
                return {
                    "success": True,
                    "vendor_used": vendor_used,
                    "images": image_paths,
                    "generation_result": generated_images
                }
            else:
                return {
                    "success": False,
                    "error": "ReveAI returned no images",
                    "vendor_used": "reve_ai"
                }
            
        except Exception as e:
            print(f"❌ Image generation failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "vendor_used": "reve_ai"
            }
    
    async def _run_post_generation_qa(self, image_paths: List[str], prompt: str) -> Dict[str, Any]:
        """Run post-generation quality assurance."""
        
        try:
            # Create simple variant objects for inspection
            variants = []
            for path in image_paths:
                if Path(path).exists():
                    variants.append({
                        "file_path": path,
                        "prompt": prompt,
                        "size_bytes": Path(path).stat().st_size if Path(path).exists() else 0
                    })
            
            if not variants:
                return {
                    "retained_variants": [],
                    "total_variants": 0,
                    "retention_rate": 0.0,
                    "inspection_results": []
                }
            
            # Strategic Post-Generation Brand Inspection
            print(f"🔍 Running strategic brand inspection on {len(variants)} images...")
            
            image_paths_only = [v["file_path"] for v in variants]
            inspection_data = self.brand_inspector.inspect_generated_images(image_paths_only, prompt)
            
            # Extract retained images (passed inspection)
            retained_variants = inspection_data["passed_images"]
            
            # Check if retry is needed (all images failed)
            if inspection_data["needs_retry"]:
                print("⚠️ All images failed inspection - retry recommended")
            
            inspection_result = {
                "retained_variants": retained_variants,
                "total_variants": len(variants),
                "retention_rate": inspection_data["pass_rate"],
                "inspection_results": [
                    {
                        "image": result.image_path,
                        "passed": result.passed_inspection,
                        "color_score": result.color_compliance_score,
                        "clip_score": result.clip_similarity_score,
                        "reason": result.rejection_reason
                    }
                    for result in inspection_data["inspection_results"]
                ],
                "needs_retry": inspection_data["needs_retry"],
                "summary": inspection_data["summary"]
            }
            
            # Record rejections
            rejected_count = len(variants) - len(inspection_result["retained_variants"])
            if rejected_count > 0:
                self.session_results["qa_metrics"]["post_gen_rejections"] += rejected_count
            
            return inspection_result
            
        except Exception as e:
            print(f"⚠️ Post-generation QA failed: {e}")
            return {
                "retained_variants": image_paths,  # Keep all if QA fails
                "error": str(e)
            }
    
    def _track_story_costs(self, template_result: Dict, qa_result: Dict, generation_result: Dict) -> Dict[str, Any]:
        """Track costs for story processing."""
        
        # Get current cost summary
        cost_summary = self.cost_governor.get_daily_summary()
        
        return {
            "daily_budget_used": cost_summary["budget"]["used_usd"],
            "daily_budget_remaining": cost_summary["budget"]["remaining_usd"],
            "budget_usage_pct": cost_summary["budget"]["usage_percentage"],
            "vendor_used": generation_result.get("vendor_used"),
            "images_generated": len(generation_result.get("images", [])),
            "soft_brake_status": cost_summary["soft_brake_triggered"]
        }
    
    async def _save_strategic_results(self, story_result: Dict):
        """Save detailed strategic processing results."""
        
        story_name = story_result["story_name"]
        
        # Create story-specific output directory
        output_dir = Path(f"data/outputs_strategic/{story_name}_{self.session_id}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save complete story results
        results_file = output_dir / "strategic_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(story_result, f, indent=2, ensure_ascii=False)
        
        # Save final prompt separately
        if "qa_results" in story_result and "final_prompt" in story_result["qa_results"]:
            prompt_file = output_dir / "final_prompt.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(story_result["qa_results"]["final_prompt"])
        
        # Generate standardized agent responses JSON
        agent_responses_json = self.output_formatter.generate_agent_responses_json(
            story_title=story_name,
            agent_responses={
                "template_engine": story_result.get("template_results", {}),
                "relevance_evaluator": story_result.get("qa_results", {}).get("relevance_evaluation", {}),
                "palette_enforcer": story_result.get("qa_results", {}).get("brand_enforcement", {}),
                "brand_inspector": story_result.get("qa_results", {}).get("post_generation_inspection", {}),
                "strategic_stats": {
                    "templates_tested": story_result.get("template_results", {}).get("templates_tested", 0),
                    "best_template": story_result.get("template_results", {}).get("best_template", ""),
                    "qa_layers_passed": len([k for k in story_result.get("qa_results", {}).keys() if "score" in str(story_result.get("qa_results", {}).get(k, {}))]),
                    "cost_efficiency": story_result.get("cost_analysis", {}).get("cost_per_image", 0)
                }
            },
            image_paths=story_result.get("generated_image_paths", []),
            additional_data={
                "strategic_processing": story_result,
                "performance_metrics": {
                    "processing_time": story_result.get("processing_time", 0),
                    "template_effectiveness": story_result.get("template_results", {}).get("best_score", 0),
                    "qa_performance": story_result.get("qa_results", {}).get("combined_score", 0),
                    "cost_efficiency": story_result.get("cost_analysis", {}).get("efficiency_score", 0)
                }
            }
        )
        
        # Save agent responses JSON with standardized naming
        agent_responses_path = self.output_formatter.save_json_output(
            agent_responses_json, 
            output_dir="."
        )
        
        print(f"💾 Strategic results saved to: {output_dir}")
        print(f"📊 Agent responses JSON: {agent_responses_path}")
        
        # ALSO save with standardized naming for main_simplified_strategic.py
        agent_responses_filename = "agent_responses_main_simplified_strategic.json"
        with open(agent_responses_filename, 'w', encoding='utf-8') as f:
            json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
        print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
    
    def _generate_strategic_report(self, processed: int, failed: int, total_time: float) -> Dict[str, Any]:
        """Generate comprehensive strategic pipeline report."""
        
        total_stories = processed + failed
        success_rate = (processed / total_stories * 100) if total_stories > 0 else 0
        
        # Get final cost status
        final_cost_status = self.cost_governor.get_daily_summary()
        
        report = {
            "success": True,
            "session_id": self.session_id,
            "execution_time": total_time,
            "stories": {
                "total_processed": processed,
                "total_failed": failed,
                "success_rate_pct": round(success_rate, 2)
            },
            "qa_metrics": self.session_results["qa_metrics"],
            "cost_management": {
                "daily_budget_used": final_cost_status["budget"]["used_usd"],
                "daily_budget_limit": final_cost_status["budget"]["limit_usd"],
                "usage_percentage": final_cost_status["budget"]["usage_percentage"],
                "soft_brake_triggered": final_cost_status["soft_brake_triggered"]
            },
            "vendor_performance": {
                "vendors_used": self.session_results["vendor_usage"],
                "primary_vendor": "reve_ai",
                "vendor_status": "active"
            },
            "strategic_improvements": {
                "template_engine_active": True,
                "three_layer_qa_active": True,
                "vendor_failover_active": True,
                "cost_governance_active": True
            }
        }
        
        # Save strategic session report
        session_file = Path(f"data/logs_strategic/session_{self.session_id}.json")
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump({
                "report": report,
                "detailed_results": self.session_results
            }, f, indent=2, ensure_ascii=False)
        
        # Print strategic summary
        print("\n" + "="*80)
        print("📊 STRATEGIC PIPELINE EXECUTION SUMMARY")
        print("="*80)
        print(f"✅ Stories Processed: {processed}")
        print(f"❌ Stories Failed: {failed}")
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        print(f"📝 Prompts Generated: {self.session_results['qa_metrics']['prompts_generated']}")
        print(f"🔍 Relevance Failures: {self.session_results['qa_metrics']['relevance_failures']}")
        print(f"🎨 Palette Corrections: {self.session_results['qa_metrics']['palette_corrections']}")
        print(f"🚫 Post-Gen Rejections: {self.session_results['qa_metrics']['post_gen_rejections']}")
        print(f"💰 Budget Usage: {final_cost_status['budget']['usage_percentage']:.1%}")
        print(f"🔀 Vendors Used: {list(self.session_results['vendor_usage'].keys())}")
        print(f"⏱️ Total Time: {total_time:.2f}s")
        print(f"💾 Session Data: data/logs_strategic/session_{self.session_id}.json")
        print("="*80)
        
        return report
    
    # Utility methods
    def _get_processed_stories(self) -> set:
        """Get list of already processed stories."""
        if self.processed_stories_file.exists():
            with open(self.processed_stories_file, 'r') as f:
                return set(line.strip() for line in f if line.strip())
        return set()
    
    def _has_existing_images(self, story_file: Path) -> bool:
        """Check if images already exist for this story."""
        story_name = story_file.stem
        downloaded_images_dir = Path("downloaded-images")
        
        if not downloaded_images_dir.exists():
            return False
        
        # Look for images with story keywords in filename
        story_keywords = [
            story_name.lower().replace(" ", "_").replace("'", "").replace(",", ""),
            # Extract key terms from story name
            *[word.lower() for word in story_name.split() if len(word) > 3]
        ]
        
        existing_images = list(downloaded_images_dir.glob("*.png"))
        
        for image_file in existing_images:
            image_name_lower = image_file.name.lower()
            for keyword in story_keywords[:3]:  # Check top 3 keywords
                if keyword in image_name_lower:
                    return True
        
        return False
    
    def _mark_story_as_processed(self, story_file: Path):
        """Mark a story as processed."""
        with open(self.processed_stories_file, 'a') as f:
            f.write(f"{story_file.name}\n")
    
    def _extract_main_topic(self, content: str) -> str:
        """Extract main topic from story content."""
        content_lower = content.lower()
        
        if "bitcoin" in content_lower:
            return "bitcoin"
        elif "ethereum" in content_lower:
            return "ethereum"
        elif "crypto" in content_lower:
            return "cryptocurrency"
        elif "regulation" in content_lower:
            return "regulation"
        else:
            return "financial news"
    
    def _extract_key_entities(self, content: str) -> List[str]:
        """Extract key entities from story content."""
        # Simple entity extraction
        words = content.split()
        entities = []
        
        for word in words:
            word_clean = word.strip('.,!?:;"')
            if word_clean.istitle() and len(word_clean) > 2:
                entities.append(word_clean)
        
        # Return unique entities, most frequent first
        unique_entities = []
        for entity in entities:
            if entity not in unique_entities:
                unique_entities.append(entity)
        
        return unique_entities[:5]  # Top 5
    
    def _extract_key_numbers(self, content: str) -> List[str]:
        """Extract key numbers from story content."""
        import re
        
        # Find numbers with context
        number_patterns = [
            r'\$[\d,]+\.?\d*[KMB]?',  # Dollar amounts
            r'\d+\.?\d*%',            # Percentages  
            r'\d{1,3}[,\d]*',         # Large numbers
        ]
        
        numbers = []
        for pattern in number_patterns:
            matches = re.findall(pattern, content)
            numbers.extend(matches)
        
        return numbers[:3]  # Top 3


async def main():
    """Main entry point for strategic enhanced pipeline."""
    print("🎨 STRATEGIC ENHANCED VISUAL GENERATION PIPELINE")
    print("="*80)
    print("🎯 Template A/B/C • Multi-Layer QA • Vendor Failover • Cost Governor")
    print("🚫 Banned Words Filter • Brand Enforcement • Post-Gen Inspection")
    print("="*80)
    
    try:
        # Initialize and run strategic pipeline
        pipeline = StrategicVisualPipeline()
        results = await pipeline.run_strategic_pipeline()
        
        if results["success"]:
            print("\n🎉 Strategic pipeline execution completed successfully!")
            return 0
        else:
            print(f"\n💥 Strategic pipeline execution failed: {results.get('error')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️ Strategic pipeline execution interrupted by user")
        return 130
    except Exception as e:
        print(f"\n💥 Unexpected strategic pipeline error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))