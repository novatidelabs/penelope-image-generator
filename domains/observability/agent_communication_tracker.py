"""
📡 AGENT COMMUNICATION TRACKER
==============================

Enhanced observability system that tracks and documents all agent-to-agent 
communications, responses, and data flow throughout the pipeline.

Features:
- Complete agent interaction logging
- Structured communication flow documentation
- Real-time pipeline state tracking
- English documentation for all processes

Author: AI Assistant for Novatide Labs
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class AgentCommunication:
    """Represents a single communication between agents."""
    timestamp: str
    source_agent: str
    target_agent: str
    message_type: str  # 'request', 'response', 'data_transfer', 'error'
    content: Dict[str, Any]
    execution_time: float
    status: str  # 'success', 'failed', 'pending'
    story_context: str


@dataclass
class PipelineExecution:
    """Represents a complete pipeline execution session."""
    session_id: str
    story_name: str
    start_time: str
    end_time: Optional[str]
    total_execution_time: float
    agent_sequence: List[str]
    communications: List[AgentCommunication]
    final_outputs: Dict[str, Any]
    success: bool
    error_summary: Optional[str]


class AgentCommunicationTracker:
    """
    Advanced tracker for agent communications and pipeline execution flow.
    
    Creates comprehensive documentation of all agent interactions, enabling
    detailed analysis of the multi-agent workflow and optimization opportunities.
    """
    
    def __init__(self, session_id: str, story_name: str):
        """Initialize the communication tracker for a pipeline session."""
        self.session_id = session_id
        self.story_name = story_name
        self.start_time = datetime.now()
        
        # Create session directory structure
        self.session_dir = Path("data/logs") / session_id / "agent_communications"
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize tracking data
        self.communications: List[AgentCommunication] = []
        self.agent_sequence: List[str] = []
        self.current_step = 0
        self.pipeline_state = {}
        
        # Create documentation files
        self._initialize_documentation()
        
        print(f"📡 Agent Communication Tracker initialized for: {story_name}")
        print(f"📁 Session directory: {self.session_dir}")
    
    def _initialize_documentation(self):
        """Create initial documentation structure."""
        
        # Create main documentation file
        self.docs_file = self.session_dir / "README.md"
        
        # Create agent-specific communication logs
        self.comm_log_file = self.session_dir / "communications_log.json"
        self.flow_diagram_file = self.session_dir / "pipeline_flow.md"
        self.summary_file = self.session_dir / "execution_summary.json"
        
        # Initialize README documentation
        readme_content = f"""# Agent Communication Log - {self.story_name}

**Session ID:** `{self.session_id}`  
**Story:** {self.story_name}  
**Started:** {self.start_time.isoformat()}

## Pipeline Overview

This documentation tracks the complete multi-agent workflow for processing the financial news story. 
Each agent's interactions, responses, and data transformations are logged below.

## Agent Architecture

The pipeline follows a Domain-Driven Design (DDD) approach with specialized agents:

1. **Story Analyzer Agent** - Analyzes content and identifies visual opportunities
2. **Prompt Designer Agent** - Creates image generation prompts using Two-Shot methodology
3. **Brand Validator Agent** - Ensures brand compliance and enhances prompts
4. **RevAI Connector Agent** - Handles image generation via RevAI platform
5. **Output Composer Agent** - Organizes and saves final outputs
6. **LangGraph Orchestrator** - Manages resilient multi-agent workflow

## Communication Flow

See `pipeline_flow.md` for detailed agent interaction sequence.
See `communications_log.json` for complete interaction data.

## Files in this Session

- `README.md` - This overview documentation
- `communications_log.json` - Complete JSON log of all agent communications
- `pipeline_flow.md` - Visual representation of the pipeline flow
- `execution_summary.json` - Final execution statistics and results
- `agent_responses/` - Individual agent response files
"""
        
        self.docs_file.write_text(readme_content)
        
        # Initialize empty communication log
        self.comm_log_file.write_text("[]")
        
        # Create agent responses directory
        self.agent_responses_dir = self.session_dir / "agent_responses"
        self.agent_responses_dir.mkdir(exist_ok=True)
    
    def log_agent_communication(self, 
                               source_agent: str,
                               target_agent: str,
                               message_type: str,
                               content: Dict[str, Any],
                               execution_time: float = 0.0,
                               status: str = "success") -> str:
        """
        Log a communication between agents.
        
        Args:
            source_agent: Name of the sending agent
            target_agent: Name of the receiving agent  
            message_type: Type of communication ('request', 'response', 'data_transfer', 'error')
            content: The actual communication content
            execution_time: Time taken for this communication
            status: Status of the communication
            
        Returns:
            Communication ID for reference
        """
        
        communication = AgentCommunication(
            timestamp=datetime.now().isoformat(),
            source_agent=source_agent,
            target_agent=target_agent,
            message_type=message_type,
            content=content,
            execution_time=execution_time,
            status=status,
            story_context=self.story_name
        )
        
        self.communications.append(communication)
        
        # Update agent sequence
        if source_agent not in self.agent_sequence:
            self.agent_sequence.append(source_agent)
        if target_agent not in self.agent_sequence:
            self.agent_sequence.append(target_agent)
        
        # Save to JSON log
        self._update_communication_log()
        
        # Save individual agent response
        self._save_agent_response(communication)
        
        # Update flow diagram
        self._update_flow_diagram()
        
        communication_id = f"{source_agent}_to_{target_agent}_{len(self.communications)}"
        
        print(f"📡 Logged communication: {source_agent} → {target_agent} ({message_type})")
        
        return communication_id
    
    def _update_communication_log(self):
        """Update the complete communication log file."""
        communications_data = [asdict(comm) for comm in self.communications]
        
        with open(self.comm_log_file, 'w') as f:
            json.dump(communications_data, f, indent=2, ensure_ascii=False)
    
    def _save_agent_response(self, communication: AgentCommunication):
        """Save individual agent response to dedicated file."""
        
        agent_file = self.agent_responses_dir / f"{communication.source_agent}_responses.json"
        
        # Load existing responses or create new
        if agent_file.exists():
            with open(agent_file, 'r') as f:
                responses = json.load(f)
        else:
            responses = []
        
        # Add new response
        responses.append(asdict(communication))
        
        # Save updated responses
        with open(agent_file, 'w') as f:
            json.dump(responses, f, indent=2, ensure_ascii=False)
    
    def _update_flow_diagram(self):
        """Update the pipeline flow diagram documentation."""
        
        flow_content = f"""# Pipeline Flow Diagram - {self.story_name}

## Agent Interaction Sequence

```mermaid
graph TD
"""
        
        # Generate flow diagram based on communications
        for i, comm in enumerate(self.communications, 1):
            flow_content += f"    {comm.source_agent} -->|{comm.message_type}| {comm.target_agent}\n"
        
        flow_content += """
```

## Communication Timeline

| Step | Time | Source Agent | Target Agent | Type | Status | Duration |
|------|------|--------------|--------------|------|--------|----------|
"""
        
        for i, comm in enumerate(self.communications, 1):
            timestamp = datetime.fromisoformat(comm.timestamp).strftime("%H:%M:%S")
            flow_content += f"| {i} | {timestamp} | {comm.source_agent} | {comm.target_agent} | {comm.message_type} | {comm.status} | {comm.execution_time:.2f}s |\n"
        
        flow_content += f"""
## Current Pipeline State

- **Total Communications:** {len(self.communications)}
- **Active Agents:** {len(set(self.agent_sequence))}
- **Agent Sequence:** {' → '.join(self.agent_sequence)}
- **Session Duration:** {(datetime.now() - self.start_time).total_seconds():.1f}s
"""
        
        self.flow_diagram_file.write_text(flow_content)
    
    def finalize_session(self, 
                        final_outputs: Dict[str, Any],
                        success: bool,
                        error_summary: Optional[str] = None):
        """
        Finalize the session and create comprehensive documentation.
        
        Args:
            final_outputs: Final pipeline outputs
            success: Whether the pipeline succeeded
            error_summary: Summary of any errors encountered
        """
        
        end_time = datetime.now()
        total_time = (end_time - self.start_time).total_seconds()
        
        # Create pipeline execution summary
        execution = PipelineExecution(
            session_id=self.session_id,
            story_name=self.story_name,
            start_time=self.start_time.isoformat(),
            end_time=end_time.isoformat(),
            total_execution_time=total_time,
            agent_sequence=self.agent_sequence,
            communications=self.communications,
            final_outputs=final_outputs,
            success=success,
            error_summary=error_summary
        )
        
        # Save execution summary
        with open(self.summary_file, 'w') as f:
            json.dump(asdict(execution), f, indent=2, ensure_ascii=False)
        
        # Update final documentation
        self._create_final_documentation(execution)
        
        print(f"📊 Session finalized: {len(self.communications)} communications logged")
        print(f"📁 Complete documentation saved to: {self.session_dir}")
        
        return execution
    
    def _create_final_documentation(self, execution: PipelineExecution):
        """Create final comprehensive documentation."""
        
        # Update README with final results
        final_readme = f"""# Agent Communication Log - {self.story_name}

**Session ID:** `{self.session_id}`  
**Story:** {self.story_name}  
**Duration:** {execution.total_execution_time:.2f} seconds  
**Status:** {'✅ SUCCESS' if execution.success else '❌ FAILED'}

## Pipeline Results

- **Total Communications:** {len(execution.communications)}
- **Agents Involved:** {len(set(execution.agent_sequence))}
- **Success Rate:** {'100%' if execution.success else '0%'}
- **Error Summary:** {execution.error_summary or 'None'}

## Final Outputs

```json
{json.dumps(execution.final_outputs, indent=2)}
```

## Agent Performance

| Agent | Communications | Avg Response Time | Success Rate |
|-------|----------------|-------------------|--------------|
"""
        
        # Calculate agent statistics
        agent_stats = {}
        for comm in execution.communications:
            agent = comm.source_agent
            if agent not in agent_stats:
                agent_stats[agent] = {'count': 0, 'total_time': 0, 'successes': 0}
            
            agent_stats[agent]['count'] += 1
            agent_stats[agent]['total_time'] += comm.execution_time
            if comm.status == 'success':
                agent_stats[agent]['successes'] += 1
        
        for agent, stats in agent_stats.items():
            avg_time = stats['total_time'] / stats['count'] if stats['count'] > 0 else 0
            success_rate = (stats['successes'] / stats['count'] * 100) if stats['count'] > 0 else 0
            final_readme += f"| {agent} | {stats['count']} | {avg_time:.2f}s | {success_rate:.1f}% |\n"
        
        final_readme += f"""
## Complete Documentation Files

- `communications_log.json` - Complete JSON log of all agent communications
- `pipeline_flow.md` - Visual representation of the pipeline flow  
- `execution_summary.json` - Final execution statistics and results
- `agent_responses/` - Individual agent response files organized by agent

## Session Analysis

This session demonstrates the multi-agent financial news processing pipeline in action.
Each agent specializes in a specific domain (analysis, prompt generation, validation, etc.)
and communicates through well-defined interfaces for robust, scalable processing.

**Generated on:** {datetime.now().isoformat()}
"""
        
        self.docs_file.write_text(final_readme)