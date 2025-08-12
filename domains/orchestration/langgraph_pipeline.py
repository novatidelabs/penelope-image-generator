"""
🔀 LANGGRAPH MULTI-AGENT ORCHESTRATION
=======================================

LangGraph-based orchestration for resilient multi-agent image generation pipeline.
Provides robust workflow management with error recovery and parallel processing.

Author: AI Assistant for Novatide Labs
"""

from typing import Dict, Any, List, Optional, TypedDict
from pathlib import Path
import json
import time
from datetime import datetime
from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

# Import domain agents
from domains.analysis.story_analyzer import TopStoryAnalyzerAgent
from domains.prompt_generation.prompt_designer import ImagePromptDesignerAgent
from domains.validation.branding_validator import BrandingValidatorAgent
from domains.image_generation.revai_connector import RevAIConnectorAgent
from domains.storage.output_composer import OutputComposerService

# Import utilities
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent
from domains.observability.agent_communication_tracker import AgentCommunicationTracker


class PipelineState(TypedDict):
    """State schema for the LangGraph pipeline."""
    # Input data
    story_file: str
    story_name: str
    
    # Processing results
    analysis_result: Dict[str, Any]
    prompt_result: Dict[str, Any]
    validation_result: Dict[str, Any]
    generation_result: Dict[str, Any]
    composition_result: Dict[str, Any]
    
    # Pipeline metadata
    current_step: str
    errors: List[str]
    retry_count: int
    start_time: float
    step_times: Dict[str, float]
    
    # Communication tracking
    comm_tracker: Any  # AgentCommunicationTracker instance
    
    # Success flags
    analysis_success: bool
    prompt_success: bool
    validation_success: bool
    generation_success: bool
    composition_success: bool


class LangGraphPipelineOrchestrator:
    """LangGraph-based pipeline orchestrator for resilient multi-agent workflows."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        
        # Initialize agents
        self.story_analyzer = TopStoryAnalyzerAgent(config, logger)
        self.prompt_designer = ImagePromptDesignerAgent(config, logger)
        self.branding_validator = BrandingValidatorAgent(config, logger)
        self.revai_connector = RevAIConnectorAgent(config, logger)
        self.output_composer = OutputComposerService(config, logger)
        
        # Build LangGraph workflow
        self.workflow = self._build_workflow()
        
        print("🔀 LangGraph Multi-Agent Pipeline Orchestrator initialized")
    
    def _build_workflow(self) -> CompiledStateGraph:
        """Build the LangGraph workflow for the pipeline."""
        
        # Create state graph
        workflow = StateGraph(PipelineState)
        
        # Add nodes for each pipeline step
        workflow.add_node("analyze_story", self._analyze_story_node)
        workflow.add_node("design_prompts", self._design_prompts_node)
        workflow.add_node("validate_branding", self._validate_branding_node)
        workflow.add_node("save_agent_responses", self._save_agent_responses_node)
        workflow.add_node("generate_images", self._generate_images_node)
        workflow.add_node("compose_outputs", self._compose_outputs_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Define workflow edges
        workflow.set_entry_point("analyze_story")
        
        # Story analysis transitions
        workflow.add_conditional_edges(
            "analyze_story",
            self._should_continue_after_analysis,
            {
                "continue": "design_prompts",
                "retry": "analyze_story",
                "error": "handle_error"
            }
        )
        
        # Prompt design transitions
        workflow.add_conditional_edges(
            "design_prompts",
            self._should_continue_after_prompts,
            {
                "continue": "validate_branding",
                "retry": "design_prompts",
                "error": "handle_error"
            }
        )
        
        # Branding validation transitions
        workflow.add_conditional_edges(
            "validate_branding",
            self._should_continue_after_validation,
            {
                "continue": "save_agent_responses",
                "retry": "validate_branding",
                "error": "handle_error"
            }
        )
        
        # Save responses then generate images
        workflow.add_edge("save_agent_responses", "generate_images")
        
        # Image generation transitions
        workflow.add_conditional_edges(
            "generate_images",
            self._should_continue_after_generation,
            {
                "continue": "compose_outputs",
                "retry": "generate_images",
                "error": "handle_error"
            }
        )
        
        # Output composition transitions
        workflow.add_conditional_edges(
            "compose_outputs",
            self._should_continue_after_composition,
            {
                "complete": END,
                "retry": "compose_outputs",
                "error": "handle_error"
            }
        )
        
        # Error handling transitions
        workflow.add_conditional_edges(
            "handle_error",
            self._should_continue_after_error,
            {
                "retry": "analyze_story",
                "complete": END
            }
        )
        
        return workflow.compile()
    
    async def execute_pipeline(self, story_file: Path) -> Dict[str, Any]:
        """Execute the complete pipeline using LangGraph orchestration."""
        
        start_time = time.time()
        story_name = story_file.stem
        
        # Initialize communication tracker
        session_id = self.logger.session_id
        comm_tracker = AgentCommunicationTracker(session_id, story_name)
        
        # Initialize pipeline state
        initial_state: PipelineState = {
            "story_file": str(story_file),
            "story_name": story_name,
            "analysis_result": {},
            "prompt_result": {},
            "validation_result": {},
            "generation_result": {},
            "composition_result": {},
            "current_step": "analyze_story",
            "errors": [],
            "retry_count": 0,
            "start_time": start_time,
            "step_times": {},
            "comm_tracker": comm_tracker,
            "analysis_success": False,
            "prompt_success": False,
            "validation_success": False,
            "generation_success": False,
            "composition_success": False
        }
        
        try:
            print(f"🔀 Starting LangGraph pipeline execution for: {story_name}")
            
            # Execute workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            execution_time = time.time() - start_time
            
            # Finalize communication tracker
            comm_tracker = final_state.get("comm_tracker")
            if comm_tracker:
                final_outputs = {
                    "analysis": final_state.get("analysis_result", {}),
                    "prompts": final_state.get("prompt_result", {}),
                    "validation": final_state.get("validation_result", {}),
                    "generation": final_state.get("generation_result", {}),
                    "composition": final_state.get("composition_result", {})
                }
                
                error_summary = '; '.join(final_state.get("errors", [])) if final_state.get("errors") else None
                execution_summary = comm_tracker.finalize_session(
                    final_outputs=final_outputs,
                    success=final_state.get("composition_success", False),
                    error_summary=error_summary
                )
            
            # Generate execution summary
            result = {
                "success": final_state.get("composition_success", False),
                "story_name": story_name,
                "execution_time": execution_time,
                "pipeline_state": final_state,
                "step_times": final_state.get("step_times", {}),
                "errors": final_state.get("errors", []),
                "retry_count": final_state.get("retry_count", 0),
                "orchestration": "LangGraph Multi-Agent",
                "communication_logs": comm_tracker.session_dir if comm_tracker else None
            }
            
            # Log pipeline execution
            self.logger.log_agent_interaction(
                "LangGraphOrchestrator",
                "execute_pipeline",
                {"story_file": str(story_file)},
                result,
                execution_time,
                story_name
            )
            
            print(f"🎉 LangGraph pipeline execution completed!")
            print(f"✅ Success: {result['success']}")
            print(f"⏱️ Total time: {execution_time:.1f}s")
            print(f"🔄 Retries: {result['retry_count']}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"LangGraph pipeline execution failed: {str(e)}"
            
            self.logger.log_error("LangGraphOrchestrator", error_msg, "", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time,
                "story_name": story_name,
                "orchestration": "LangGraph Multi-Agent (Failed)"
            }
    
    # Node implementations
    async def _analyze_story_node(self, state: PipelineState) -> PipelineState:
        """Story analysis node."""
        step_start = time.time()
        state["current_step"] = "analyze_story"
        
        try:
            story_file = Path(state["story_file"])
            
            # Log communication: Orchestrator requests analysis from Story Analyzer
            comm_tracker = state.get("comm_tracker")
            if comm_tracker:
                comm_tracker.log_agent_communication(
                    source_agent="LangGraphOrchestrator",
                    target_agent="StoryAnalyzer",
                    message_type="request",
                    content={"story_file": str(story_file), "task": "analyze_story"},
                    status="pending"
                )
            
            result = await self.story_analyzer.analyze_story(story_file)
            
            state["analysis_result"] = result
            state["analysis_success"] = result.get("success", False)
            execution_time = time.time() - step_start
            state["step_times"]["analyze_story"] = execution_time
            
            # Log communication: Story Analyzer responds with analysis
            if comm_tracker:
                comm_tracker.log_agent_communication(
                    source_agent="StoryAnalyzer",
                    target_agent="LangGraphOrchestrator",
                    message_type="response",
                    content={"analysis_result": result, "success": state["analysis_success"]},
                    execution_time=execution_time,
                    status="success" if state["analysis_success"] else "failed"
                )
            
            if not state["analysis_success"]:
                state["errors"].append(f"Story analysis failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            state["analysis_success"] = False
            state["errors"].append(f"Story analysis exception: {str(e)}")
            execution_time = time.time() - step_start
            state["step_times"]["analyze_story"] = execution_time
            
            # Log communication error
            if comm_tracker:
                comm_tracker.log_agent_communication(
                    source_agent="StoryAnalyzer",
                    target_agent="LangGraphOrchestrator",
                    message_type="error",
                    content={"error": str(e)},
                    execution_time=execution_time,
                    status="failed"
                )
        
        return state
    
    async def _design_prompts_node(self, state: PipelineState) -> PipelineState:
        """Prompt design node."""
        step_start = time.time()
        state["current_step"] = "design_prompts"
        
        try:
            story_file = Path(state["story_file"])
            analysis_data = state["analysis_result"].get("data", {})
            
            result = await self.prompt_designer.design_prompts(story_file, analysis_data)
            
            state["prompt_result"] = result
            state["prompt_success"] = result.get("success", False)
            state["step_times"]["design_prompts"] = time.time() - step_start
            
            if not state["prompt_success"]:
                state["errors"].append(f"Prompt design failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            state["prompt_success"] = False
            state["errors"].append(f"Prompt design exception: {str(e)}")
            state["step_times"]["design_prompts"] = time.time() - step_start
        
        return state
    
    async def _validate_branding_node(self, state: PipelineState) -> PipelineState:
        """Branding validation node."""
        step_start = time.time()
        state["current_step"] = "validate_branding"
        
        try:
            prompt_data = state["prompt_result"].get("data", {})
            result = await self.branding_validator.validate_prompts(prompt_data)
            
            state["validation_result"] = result
            state["validation_success"] = result.get("success", False)
            state["step_times"]["validate_branding"] = time.time() - step_start
            
            if not state["validation_success"]:
                state["errors"].append(f"Branding validation failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            state["validation_success"] = False
            state["errors"].append(f"Branding validation exception: {str(e)}")
            state["step_times"]["validate_branding"] = time.time() - step_start
        
        return state
    
    async def _save_agent_responses_node(self, state: PipelineState) -> PipelineState:
        """Save all agent responses to JSON before image generation."""
        step_start = time.time()
        state["current_step"] = "save_agent_responses"
        
        try:
            story_file = Path(state["story_file"])
            story_name = story_file.stem
            
            # Consolidate all agent responses
            consolidated_responses = {
                "story_metadata": {
                    "story_name": story_name,
                    "story_file": str(story_file),
                    "processing_timestamp": datetime.now().isoformat(),
                    "pipeline_session": getattr(self.logger, 'session_id', 'unknown')
                },
                "story_analysis": state.get("analysis_result", {}),
                "prompt_design": state.get("prompt_result", {}),
                "branding_validation": state.get("validation_result", {}),
                "pipeline_state": {
                    "step_times": state.get("step_times", {}),
                    "retry_count": state.get("retry_count", 0),
                    "current_step": state.get("current_step", "save_agent_responses")
                }
            }
            
            # Save to main responses file
            responses_dir = Path("data/outputs") / story_name
            responses_dir.mkdir(parents=True, exist_ok=True)
            
            responses_file = responses_dir / "agent_responses_consolidated.json"
            
            with open(responses_file, 'w', encoding='utf-8') as f:
                json.dump(consolidated_responses, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved consolidated agent responses to: {responses_file}")
            print(f"📊 Responses include: Story Analysis, Prompt Design, Branding Validation")
            
            # Also save to observability logs
            if hasattr(self.logger, 'log_agent_interaction'):
                self.logger.log_agent_interaction(
                    "LangGraphOrchestrator",
                    f"Consolidated agent responses saved for {story_name}",
                    "consolidated_responses",
                    story_name
                )
            
            state["responses_saved"] = True
            state["responses_file"] = str(responses_file)
            state["step_times"]["save_agent_responses"] = time.time() - step_start
            
        except Exception as e:
            print(f"⚠️ Failed to save agent responses: {e}")
            state["responses_saved"] = False
            state["errors"] = state.get("errors", []) + [f"Failed to save responses: {str(e)}"]
            state["step_times"]["save_agent_responses"] = time.time() - step_start
        
        return state
    
    async def _generate_images_node(self, state: PipelineState) -> PipelineState:
        """Image generation node."""
        step_start = time.time()
        state["current_step"] = "generate_images"
        
        try:
            validation_data = state["validation_result"].get("data", {})
            validated_prompts = validation_data.get("validated_prompts", [])
            
            result = await self.revai_connector.generate_images(validated_prompts)
            
            state["generation_result"] = result
            state["generation_success"] = result.get("success", False)
            state["step_times"]["generate_images"] = time.time() - step_start
            
            if not state["generation_success"]:
                state["errors"].append(f"Image generation failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            state["generation_success"] = False
            state["errors"].append(f"Image generation exception: {str(e)}")
            state["step_times"]["generate_images"] = time.time() - step_start
        
        return state
    
    async def _compose_outputs_node(self, state: PipelineState) -> PipelineState:
        """Output composition node."""
        step_start = time.time()
        state["current_step"] = "compose_outputs"
        
        try:
            story_file = Path(state["story_file"])
            
            result = await self.output_composer.compose_outputs(
                story_file=story_file,
                analysis_data=state["analysis_result"],
                prompt_data=state["prompt_result"],
                validation_data=state["validation_result"],
                generation_data=state["generation_result"]
            )
            
            state["composition_result"] = result
            state["composition_success"] = result.get("success", False)
            state["step_times"]["compose_outputs"] = time.time() - step_start
            
            if not state["composition_success"]:
                state["errors"].append(f"Output composition failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            state["composition_success"] = False
            state["errors"].append(f"Output composition exception: {str(e)}")
            state["step_times"]["compose_outputs"] = time.time() - step_start
        
        return state
    
    async def _handle_error_node(self, state: PipelineState) -> PipelineState:
        """Error handling node."""
        state["current_step"] = "handle_error"
        
        print(f"⚠️ Handling errors in step: {state.get('current_step', 'unknown')}")
        for error in state.get("errors", []):
            print(f"❌ Error: {error}")
        
        # Increment retry count
        state["retry_count"] = state.get("retry_count", 0) + 1
        
        return state
    
    # Conditional edge functions
    def _should_continue_after_analysis(self, state: PipelineState) -> str:
        """Determine next step after story analysis."""
        if state.get("analysis_success"):
            return "continue"
        elif state.get("retry_count", 0) < 2:
            return "retry"
        else:
            return "error"
    
    def _should_continue_after_prompts(self, state: PipelineState) -> str:
        """Determine next step after prompt design."""
        if state.get("prompt_success"):
            return "continue"
        elif state.get("retry_count", 0) < 2:
            return "retry"
        else:
            return "error"
    
    def _should_continue_after_validation(self, state: PipelineState) -> str:
        """Determine next step after branding validation."""
        if state.get("validation_success"):
            return "continue"
        elif state.get("retry_count", 0) < 2:
            return "retry"
        else:
            return "error"
    
    def _should_continue_after_generation(self, state: PipelineState) -> str:
        """Determine next step after image generation."""
        if state.get("generation_success"):
            return "continue"
        elif state.get("retry_count", 0) < 1:  # Less retries for expensive generation
            return "retry"
        else:
            return "error"
    
    def _should_continue_after_composition(self, state: PipelineState) -> str:
        """Determine next step after output composition."""
        if state.get("composition_success"):
            return "complete"
        elif state.get("retry_count", 0) < 1:
            return "retry"
        else:
            return "error"
    
    def _should_continue_after_error(self, state: PipelineState) -> str:
        """Determine if pipeline should continue after error handling."""
        max_retries = 3
        
        if state.get("retry_count", 0) < max_retries:
            print(f"🔄 Retrying pipeline (attempt {state.get('retry_count', 0) + 1}/{max_retries})")
            return "retry"
        else:
            print(f"💥 Maximum retries ({max_retries}) exceeded, stopping pipeline")
            return "complete"