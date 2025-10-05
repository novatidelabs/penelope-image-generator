"""
Observability Infrastructure
============================

Centralized logging and monitoring infrastructure for tracking
system operations, performance metrics, and business events.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
import uuid


@dataclass
class LogEvent:
    """Structured log event"""
    id: str
    timestamp: datetime
    event_type: str
    component: str
    data: Dict[str, Any]
    session_id: Optional[str] = None
    story_id: Optional[str] = None
    level: str = "INFO"


class ObservabilityLogger:
    """
    Centralized observability logger for the application.
    
    Provides structured logging with support for different event types,
    session tracking, and performance monitoring.
    """
    
    def __init__(self, logs_directory: Path, session_id: Optional[str] = None):
        self.logs_directory = logs_directory
        self.session_id = session_id or str(uuid.uuid4())
        self.logs_directory.mkdir(exist_ok=True)
        
        # Setup structured logging
        self.setup_logging()
        
        # Event storage
        self.events: List[LogEvent] = []
        self.session_file = self.logs_directory / f"session_{self.session_id}.json"
        
        self.logger = logging.getLogger(f"observability.{self.session_id}")
        
        # Log session start
        self.log_session_event("session_started", {"session_id": self.session_id})
    
    def setup_logging(self):
        """Setup structured logging configuration"""
        # Create session-specific log file
        log_file = self.logs_directory / f"session_{self.session_id}.log"
        
        # Configure logger
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        
        # File handler for structured logs
        file_handler = logging.FileHandler(log_file)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        
        # Console handler for immediate feedback
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        
        # Add handlers if not already present
        if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
            logger.addHandler(file_handler)
        if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
            logger.addHandler(console_handler)
    
    def log_event(
        self,
        event_type: str,
        component: str,
        data: Dict[str, Any],
        level: str = "INFO",
        story_id: Optional[str] = None
    ) -> LogEvent:
        """Log a structured event"""
        event = LogEvent(
            id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            event_type=event_type,
            component=component,
            data=data,
            session_id=self.session_id,
            story_id=story_id,
            level=level
        )
        
        self.events.append(event)
        
        # Log to standard logger
        log_message = f"[{component}] {event_type}: {json.dumps(data)}"
        getattr(self.logger, level.lower())(log_message)
        
        # Save to session file
        self._save_session_events()
        
        return event
    
    def log_session_event(self, event_type: str, data: Dict[str, Any]) -> LogEvent:
        """Log a session-level event"""
        return self.log_event(event_type, "session", data)
    
    def log_story_event(
        self, 
        story_id: str, 
        event_type: str, 
        data: Dict[str, Any],
        level: str = "INFO"
    ) -> LogEvent:
        """Log a story-specific event"""
        return self.log_event(event_type, "story", data, level, story_id)
    
    def log_agent_interaction(
        self,
        agent_name: str,
        action: str,
        input_data: Dict[str, Any],
        output_data: Optional[Dict[str, Any]] = None,
        story_id: Optional[str] = None,
        execution_time_ms: Optional[float] = None
    ) -> LogEvent:
        """Log an agent interaction event"""
        data = {
            "agent": agent_name,
            "action": action,
            "input": input_data,
            "output": output_data,
            "execution_time_ms": execution_time_ms
        }
        
        return self.log_event("agent_interaction", "agent", data, story_id=story_id)
    
    def log_performance_metric(
        self,
        metric_name: str,
        value: float,
        unit: str,
        component: str,
        additional_data: Optional[Dict[str, Any]] = None
    ) -> LogEvent:
        """Log a performance metric"""
        data = {
            "metric": metric_name,
            "value": value,
            "unit": unit,
            "additional_data": additional_data or {}
        }
        
        return self.log_event("performance_metric", component, data)
    
    def log_error(
        self,
        error: Exception,
        component: str,
        context: Dict[str, Any],
        story_id: Optional[str] = None
    ) -> LogEvent:
        """Log an error event"""
        data = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context
        }
        
        return self.log_event("error", component, data, "ERROR", story_id)
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of the current session"""
        event_counts = {}
        error_count = 0
        performance_metrics = []
        
        for event in self.events:
            # Count event types
            event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1
            
            # Count errors
            if event.level == "ERROR":
                error_count += 1
            
            # Collect performance metrics
            if event.event_type == "performance_metric":
                performance_metrics.append(event.data)
        
        return {
            "session_id": self.session_id,
            "total_events": len(self.events),
            "event_counts": event_counts,
            "error_count": error_count,
            "performance_metrics": performance_metrics,
            "session_duration_minutes": self._get_session_duration_minutes(),
            "started_at": self.events[0].timestamp.isoformat() if self.events else None
        }
    
    def get_story_events(self, story_id: str) -> List[LogEvent]:
        """Get all events for a specific story"""
        return [event for event in self.events if event.story_id == story_id]
    
    def get_events_by_type(self, event_type: str) -> List[LogEvent]:
        """Get all events of a specific type"""
        return [event for event in self.events if event.event_type == event_type]
    
    def export_session_report(self, output_file: Optional[Path] = None) -> Path:
        """Export comprehensive session report"""
        if not output_file:
            output_file = self.logs_directory / f"session_report_{self.session_id}.json"
        
        report = {
            "session_summary": self.get_session_summary(),
            "all_events": [self._serialize_event(event) for event in self.events]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        self.logger.info(f"Session report exported to: {output_file}")
        return output_file
    
    def _save_session_events(self):
        """Save current events to session file"""
        try:
            events_data = [self._serialize_event(event) for event in self.events]
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(events_data, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            self.logger.error(f"Failed to save session events: {str(e)}")
    
    def _serialize_event(self, event: LogEvent) -> Dict[str, Any]:
        """Serialize event to dictionary"""
        return {
            **asdict(event),
            "timestamp": event.timestamp.isoformat()
        }
    
    def _get_session_duration_minutes(self) -> float:
        """Calculate session duration in minutes"""
        if len(self.events) < 2:
            return 0.0
        
        start_time = self.events[0].timestamp
        end_time = self.events[-1].timestamp
        duration = end_time - start_time
        
        return duration.total_seconds() / 60.0
    
    def close_session(self):
        """Close the current session and finalize logs"""
        self.log_session_event("session_ended", self.get_session_summary())
        self.export_session_report()
        self.logger.info(f"Session {self.session_id} closed successfully")

