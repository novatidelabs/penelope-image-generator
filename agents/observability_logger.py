#!/usr/bin/env python3
"""
📊 OBSERVABILITY LOGGER AGENT
=============================

Autonomous agent responsible for complete pipeline observability and logging.
Tracks all agent interactions, decisions, and outcomes for full transparency.

Author: AI Assistant for Novatide Labs
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging


class ObservabilityLoggerAgent:
    """
    Autonomous agent for complete pipeline observability.
    
    Provides comprehensive logging of all agent interactions, decisions,
    and pipeline execution for transparency and debugging.
    """
    
    def __init__(self):
        """Initialize the observability logger agent."""
        self.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.session_dir = Path("data/logs") / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Session tracking
        self.session_data = {
            "session_id": self.session_id,
            "start_time": datetime.now().isoformat(),
            "pipeline_steps": [],
            "agent_interactions": {},
            "errors": [],
            "metrics": {},
            "story_processing": {}
        }
        
        # File paths
        self.session_file = self.session_dir / "session_complete.json"
        self.agent_log_file = self.session_dir / "agent_interactions.json"
        self.pipeline_log_file = self.session_dir / "pipeline_execution.log"
        
        # Setup detailed logging
        self._setup_detailed_logging()
        
        print(f"📊 Observability Logger initialized: {self.session_dir}")
    
    def _setup_detailed_logging(self):
        """Setup detailed file logging."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.pipeline_log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('ObservabilityLogger')
    
    def start_session(self, pipeline_name: str):
        """Start a new observability session."""
        self.session_data["pipeline_name"] = pipeline_name
        self.session_data["session_start"] = datetime.now().isoformat()
        
        self.logger.info(f"🚀 Started observability session: {self.session_id}")
        self._save_session()
    
    def log_story_start(self, story_name: str, story_content: str):
        """Log the start of story processing."""
        story_data = {
            "story_name": story_name,
            "content_length": len(story_content),
            "start_time": datetime.now().isoformat(),
            "content_preview": story_content[:200] + "..." if len(story_content) > 200 else story_content,
            "agents": {},
            "pipeline_steps": [],
            "generated_images": []
        }
        
        self.session_data["story_processing"][story_name] = story_data
        self.logger.info(f"📰 Story processing started: {story_name}")
        self._save_session()
    
    def log_agent_interaction(self, agent_name: str, action: str, input_data: Any, 
                            output_data: Any, execution_time: float = None, 
                            story_name: str = None):
        """Log a complete agent interaction."""
        
        timestamp = datetime.now().isoformat()
        interaction_data = {
            "agent": agent_name,
            "action": action,
            "timestamp": timestamp,
            "execution_time_seconds": execution_time,
            "input_data": self._sanitize_for_json(input_data),
            "output_data": self._sanitize_for_json(output_data),
            "success": output_data is not None and not isinstance(output_data, Exception),
            "story_name": story_name
        }
        
        # Add to pipeline steps
        self.session_data["pipeline_steps"].append(interaction_data)
        
        # Add to agent-specific interactions
        if agent_name not in self.session_data["agent_interactions"]:
            self.session_data["agent_interactions"][agent_name] = []
        self.session_data["agent_interactions"][agent_name].append(interaction_data)
        
        # Add to story-specific tracking
        if story_name and story_name in self.session_data["story_processing"]:
            story_data = self.session_data["story_processing"][story_name]
            if agent_name not in story_data["agents"]:
                story_data["agents"][agent_name] = []
            story_data["agents"][agent_name].append(interaction_data)
            story_data["pipeline_steps"].append(interaction_data)
        
        # Log to file
        success_emoji = "✅" if interaction_data["success"] else "❌"
        self.logger.info(f"🤖 {agent_name} - {action}: {success_emoji}")
        
        self._save_session()
    
    def log_openai_interaction(self, agent_name: str, prompt: str, response: str, 
                              model: str = "gpt-4", tokens_used: int = None, 
                              story_name: str = None):
        """Log OpenAI API interactions for transparency."""
        
        openai_data = {
            "agent": agent_name,
            "model": model,
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt[:500] + "..." if len(prompt) > 500 else prompt,
            "response": response,
            "tokens_used": tokens_used,
            "response_length": len(response),
            "story_name": story_name
        }
        
        # Save to specific OpenAI interactions file
        openai_file = self.session_dir / f"openai_interactions_{agent_name.lower()}.json"
        
        if openai_file.exists():
            with open(openai_file, 'r') as f:
                interactions = json.load(f)
        else:
            interactions = []
        
        interactions.append(openai_data)
        
        with open(openai_file, 'w') as f:
            json.dump(interactions, f, indent=2)
        
        self.logger.info(f"🧠 OpenAI interaction logged for {agent_name}: {len(response)} chars")
        
        # Also add to story tracking
        if story_name and story_name in self.session_data["story_processing"]:
            story_data = self.session_data["story_processing"][story_name]
            if "openai_interactions" not in story_data:
                story_data["openai_interactions"] = []
            story_data["openai_interactions"].append(openai_data)
    
    def log_reve_generation(self, prompt: str, generated_images: List[str], 
                           execution_time: float, story_name: str = None):
        """Log Reve AI image generation results."""
        
        reve_data = {
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "images_generated": len(generated_images),
            "image_paths": generated_images,
            "execution_time_seconds": execution_time,
            "success": len(generated_images) > 0,
            "story_name": story_name
        }
        
        # Save to Reve-specific file
        reve_file = self.session_dir / "reve_generations.json"
        
        if reve_file.exists():
            with open(reve_file, 'r') as f:
                generations = json.load(f)
        else:
            generations = []
        
        generations.append(reve_data)
        
        with open(reve_file, 'w') as f:
            json.dump(generations, f, indent=2)
        
        self.logger.info(f"🎨 Reve Generation: {len(generated_images)} images in {execution_time:.1f}s")
        
        # Add to story tracking
        if story_name and story_name in self.session_data["story_processing"]:
            story_data = self.session_data["story_processing"][story_name]
            if "reve_generations" not in story_data:
                story_data["reve_generations"] = []
            story_data["reve_generations"].append(reve_data)
            story_data["generated_images"].extend(generated_images)
    
    def log_error(self, agent_name: str, error_message: str, context: str = "", 
                 story_name: str = None):
        """Log errors with full context."""
        
        error_data = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "error_message": error_message,
            "context": context,
            "story_name": story_name
        }
        
        self.session_data["errors"].append(error_data)
        
        # Save to errors file
        self.session_dir.mkdir(parents=True, exist_ok=True)
        errors_file = self.session_dir / "errors.json"
        
        if errors_file.exists():
            with open(errors_file, 'r') as f:
                errors = json.load(f)
        else:
            errors = []
        
        errors.append(error_data)
        
        with open(errors_file, 'w') as f:
            json.dump(errors, f, indent=2)
        
        self.logger.error(f"❌ Error in {agent_name}: {error_message}")
        self._save_session()
    
    def log_validation_result(self, validator_name: str, validation_data: Dict[str, Any], 
                             story_name: str = None):
        """Log validation results."""
        
        validation_result = {
            "timestamp": datetime.now().isoformat(),
            "validator": validator_name,
            "validation_data": validation_data,
            "story_name": story_name
        }
        
        if "validations" not in self.session_data["metrics"]:
            self.session_data["metrics"]["validations"] = []
        
        self.session_data["metrics"]["validations"].append(validation_result)
        
        # Save to validation file
        validation_file = self.session_dir / "validation_results.json"
        
        if validation_file.exists():
            with open(validation_file, 'r') as f:
                validations = json.load(f)
        else:
            validations = []
        
        validations.append(validation_result)
        
        with open(validation_file, 'w') as f:
            json.dump(validations, f, indent=2)
        
        self.logger.info(f"✅ Validation logged: {validator_name}")
        self._save_session()
    
    def log_story_completion(self, story_name: str, success: bool, total_images: int, 
                           total_execution_time: float):
        """Log story processing completion."""
        
        if story_name in self.session_data["story_processing"]:
            self.session_data["story_processing"][story_name].update({
                "end_time": datetime.now().isoformat(),
                "success": success,
                "total_images_generated": total_images,
                "total_execution_time_seconds": total_execution_time
            })
        
        success_emoji = "✅" if success else "❌"
        self.logger.info(f"📰 Story completed: {story_name} - {success_emoji}")
        self._save_session()
    
    def generate_summary_report(self) -> str:
        """Generate a comprehensive summary report."""
        
        total_stories = len(self.session_data["story_processing"])
        successful_stories = sum(1 for story in self.session_data["story_processing"].values() 
                               if story.get("success", False))
        total_images = sum(story.get("total_images_generated", 0) 
                          for story in self.session_data["story_processing"].values())
        total_errors = len(self.session_data["errors"])
        
        # Calculate session duration
        start_time = datetime.fromisoformat(self.session_data["start_time"])
        end_time = datetime.now()
        session_duration = (end_time - start_time).total_seconds()
        
        summary = f"""
📊 OBSERVABILITY SUMMARY REPORT
===============================

Session: {self.session_id}
Duration: {session_duration:.1f} seconds
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 PROCESSING STATISTICS:
- Stories Processed: {total_stories}
- Successful: {successful_stories}
- Failed: {total_stories - successful_stories}
        - Success Rate: {(successful_stories/total_stories*100 if total_stories > 0 else 0.0):.1f}%

🎨 IMAGE GENERATION:
- Total Images Generated: {total_images}
- Average per Story: {(total_images/successful_stories if successful_stories > 0 else 0):.1f}

❌ ERRORS:
- Total Errors: {total_errors}
        - Error Rate: {(total_errors/total_stories*100 if total_stories > 0 else 0.0):.1f}%

📁 LOG FILES CREATED:
- Session Data: session_complete.json
- Agent Interactions: agent_interactions.json  
- OpenAI Interactions: openai_interactions_*.json
- Reve Generations: reve_generations.json
- Validation Results: validation_results.json
- Errors: errors.json
- Pipeline Log: pipeline_execution.log

🎯 RECOMMENDATIONS:
{self._generate_recommendations()}
        """
        
        # Save summary to file
        summary_file = self.session_dir / "summary_report.txt"
        with open(summary_file, 'w') as f:
            f.write(summary)
        
        return summary
    
    def get_session_file(self) -> str:
        """Get the session file path."""
        return str(self.session_file)
    
    def close_session(self):
        """Close the observability session and generate final report."""
        self.session_data["end_time"] = datetime.now().isoformat()
        self._save_session()
        
        summary = self.generate_summary_report()
        print(f"📊 Observability session completed: {self.session_dir}")
        
        return summary
    
    def _generate_recommendations(self) -> str:
        """Generate recommendations based on logged data."""
        recommendations = []
        
        # Analyze error patterns
        if len(self.session_data["errors"]) > 0:
            error_agents = {}
            for error in self.session_data["errors"]:
                agent = error["agent"]
                error_agents[agent] = error_agents.get(agent, 0) + 1
            
            most_errors = max(error_agents, key=error_agents.get)
            recommendations.append(f"- Focus on {most_errors} agent (most errors: {error_agents[most_errors]})")
        
        # Analyze execution times
        pipeline_steps = self.session_data["pipeline_steps"]
        if pipeline_steps:
            total_time = sum(step.get("execution_time_seconds", 0) for step in pipeline_steps 
                           if step.get("execution_time_seconds"))
            avg_time = total_time / len(pipeline_steps) if len(pipeline_steps) > 0 else 0
            if avg_time > 30:
                recommendations.append(f"- Optimize execution time (avg: {avg_time:.1f}s)")
        
        return "\n".join(recommendations) if recommendations else "- System performing well"
    
    def _sanitize_for_json(self, data: Any) -> Any:
        """Sanitize data for JSON serialization."""
        if isinstance(data, (str, int, float, bool, type(None))):
            return data
        elif isinstance(data, (list, tuple)):
            return [self._sanitize_for_json(item) for item in data]
        elif isinstance(data, dict):
            return {str(k): self._sanitize_for_json(v) for k, v in data.items()}
        elif hasattr(data, '__dict__'):
            return self._sanitize_for_json(data.__dict__)
        else:
            return str(data)
    
    def _save_session(self):
        """Save current session data to files."""
        # Ensure directory exists
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Update session timestamp
        self.session_data["last_updated"] = datetime.now().isoformat()
        
        # Save complete session
        with open(self.session_file, 'w') as f:
            json.dump(self.session_data, f, indent=2)
        
        # Save agent interactions separately
        with open(self.agent_log_file, 'w') as f:
            json.dump(self.session_data["agent_interactions"], f, indent=2) 