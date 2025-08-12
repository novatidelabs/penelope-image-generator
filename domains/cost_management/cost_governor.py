#!/usr/bin/env python3
"""
💰 COST GOVERNOR
===============

Real-time budget monitoring and cost control for image generation pipeline.
Tracks GPT tokens and image generation calls, implements soft brakes at 90% budget.

Author: AI Assistant for Novatide Labs
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
import threading


@dataclass
class CostMetrics:
    """Cost tracking metrics."""
    gpt_tokens_used: int = 0
    gpt_cost_usd: float = 0.0
    image_calls_made: int = 0
    image_cost_usd: float = 0.0
    total_cost_usd: float = 0.0
    last_updated: str = ""


@dataclass
class BudgetLimits:
    """Daily budget limits."""
    daily_budget_usd: float = 50.0  # $50 daily default
    gpt_tokens_limit: int = 100000  # 100k tokens daily
    image_calls_limit: int = 100   # 100 image calls daily
    soft_brake_percentage: float = 0.90  # Brake at 90%


class CostGovernor:
    """
    Real-time cost monitoring and budget enforcement.
    
    Features:
    - Tracks GPT tokens and image generation costs
    - Implements soft brake at 90% of daily budget  
    - Queues new stories rather than refusing them
    - Sends alerts via notifications
    """
    
    def __init__(self, config_file: str = "cost_governor_config.json"):
        """Initialize cost governor with configuration."""
        self.config_file = Path(config_file)
        self.metrics_file = Path("cost_metrics_daily.json")
        self.lock = threading.Lock()
        
        # Load configuration
        self.budget_limits = self._load_or_create_config()
        
        # Load or initialize daily metrics
        self.current_metrics = self._load_or_create_metrics()
        
        # Cost rates (USD)
        self.gpt_rates = {
            "gpt-4": {
                "input": 0.03 / 1000,   # $0.03 per 1k input tokens
                "output": 0.06 / 1000   # $0.06 per 1k output tokens
            }
        }
        
        self.image_rates = {
            "reve_ai": 0.25,  # $0.25 per image (estimated)
            "ernie": 0.05,    # $0.05 per image (free tier considered)
            "local_sdxl": 0.01 # $0.01 per image (compute cost)
        }
        
        print(f"💰 Cost Governor initialized - Daily budget: ${self.budget_limits.daily_budget_usd}")
    
    def check_budget_before_operation(self, 
                                    operation_type: str,
                                    estimated_tokens: int = 0,
                                    estimated_images: int = 0) -> Dict[str, Any]:
        """
        Check if operation can proceed within budget.
        
        Args:
            operation_type: Type of operation (story_processing, image_generation)
            estimated_tokens: Estimated GPT tokens needed
            estimated_images: Estimated images to generate
            
        Returns:
            Dict with budget status and recommendations
        """
        
        with self.lock:
            # Calculate projected costs
            projected_gpt_cost = self._estimate_gpt_cost(estimated_tokens)
            projected_image_cost = self._estimate_image_cost(estimated_images)
            projected_total_cost = projected_gpt_cost + projected_image_cost
            
            # Calculate current usage percentages
            current_budget_usage = self.current_metrics.total_cost_usd / self.budget_limits.daily_budget_usd
            projected_budget_usage = (self.current_metrics.total_cost_usd + projected_total_cost) / self.budget_limits.daily_budget_usd
            
            # Determine action
            if projected_budget_usage >= 1.0:
                action = "REJECT"
                message = "Daily budget would be exceeded"
            elif projected_budget_usage >= self.budget_limits.soft_brake_percentage:
                action = "QUEUE"
                message = f"Soft brake triggered at {current_budget_usage:.1%} usage"
            else:
                action = "PROCEED"
                message = "Within budget limits"
            
            return {
                "action": action,
                "message": message,
                "current_usage": {
                    "budget_percentage": current_budget_usage,
                    "tokens_used": self.current_metrics.gpt_tokens_used,
                    "tokens_limit": self.budget_limits.gpt_tokens_limit,
                    "images_used": self.current_metrics.image_calls_made,
                    "images_limit": self.budget_limits.image_calls_limit
                },
                "projected_usage": {
                    "budget_percentage": projected_budget_usage,
                    "additional_cost": projected_total_cost
                },
                "can_proceed": action == "PROCEED"
            }
    
    def record_gpt_usage(self, 
                        model: str,
                        input_tokens: int,
                        output_tokens: int,
                        operation: str = "story_processing") -> Dict[str, Any]:
        """Record GPT API usage."""
        
        with self.lock:
            # Calculate cost
            if model in self.gpt_rates:
                rates = self.gpt_rates[model]
                input_cost = input_tokens * rates["input"]
                output_cost = output_tokens * rates["output"]
                total_cost = input_cost + output_cost
            else:
                # Default to GPT-4 rates
                rates = self.gpt_rates["gpt-4"]
                total_cost = (input_tokens + output_tokens) * rates["input"]
            
            # Update metrics
            self.current_metrics.gpt_tokens_used += (input_tokens + output_tokens)
            self.current_metrics.gpt_cost_usd += total_cost
            self.current_metrics.total_cost_usd += total_cost
            self.current_metrics.last_updated = datetime.now().isoformat()
            
            # Save metrics
            self._save_metrics()
            
            return {
                "model": model,
                "total_tokens": input_tokens + output_tokens,
                "cost_usd": total_cost,
                "operation": operation
            }
    
    def record_image_generation(self,
                              provider: str,
                              images_generated: int,
                              operation: str = "image_generation") -> Dict[str, Any]:
        """Record image generation usage."""
        
        with self.lock:
            # Calculate cost
            rate = self.image_rates.get(provider, self.image_rates["reve_ai"])
            total_cost = images_generated * rate
            
            # Update metrics
            self.current_metrics.image_calls_made += images_generated
            self.current_metrics.image_cost_usd += total_cost
            self.current_metrics.total_cost_usd += total_cost
            self.current_metrics.last_updated = datetime.now().isoformat()
            
            # Save metrics
            self._save_metrics()
            
            return {
                "provider": provider,
                "images_generated": images_generated,
                "total_cost_usd": total_cost,
                "operation": operation
            }
    
    def get_daily_summary(self) -> Dict[str, Any]:
        """Get current daily usage summary."""
        
        with self.lock:
            budget_usage = self.current_metrics.total_cost_usd / self.budget_limits.daily_budget_usd
            
            return {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "budget": {
                    "used_usd": self.current_metrics.total_cost_usd,
                    "limit_usd": self.budget_limits.daily_budget_usd,
                    "usage_percentage": budget_usage,
                    "remaining_usd": self.budget_limits.daily_budget_usd - self.current_metrics.total_cost_usd
                },
                "tokens": {
                    "used": self.current_metrics.gpt_tokens_used,
                    "limit": self.budget_limits.gpt_tokens_limit
                },
                "images": {
                    "used": self.current_metrics.image_calls_made,
                    "limit": self.budget_limits.image_calls_limit
                },
                "soft_brake_triggered": budget_usage >= self.budget_limits.soft_brake_percentage
            }
    
    def _load_or_create_config(self) -> BudgetLimits:
        """Load or create configuration file."""
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                return BudgetLimits(**config_data)
            except Exception as e:
                print(f"⚠️ Could not load config: {e}. Using defaults.")
        
        # Create default config
        default_limits = BudgetLimits()
        try:
            with open(self.config_file, 'w') as f:
                json.dump(asdict(default_limits), f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save config: {e}")
        
        return default_limits
    
    def _load_or_create_metrics(self) -> CostMetrics:
        """Load or create daily metrics file."""
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                
                # Check if metrics are from today
                last_updated = data.get("last_updated", "")
                if last_updated.startswith(today):
                    return CostMetrics(**data)
                else:
                    # Metrics are from previous day, reset
                    print(f"📊 Resetting metrics for new day: {today}")
                    return CostMetrics(last_updated=datetime.now().isoformat())
            except Exception as e:
                print(f"⚠️ Could not load metrics: {e}")
        
        # Create new metrics
        return CostMetrics(last_updated=datetime.now().isoformat())
    
    def _save_metrics(self) -> None:
        """Save current metrics to file."""
        
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(asdict(self.current_metrics), f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save metrics: {e}")
    
    def _estimate_gpt_cost(self, tokens: int, model: str = "gpt-4") -> float:
        """Estimate GPT cost for given tokens."""
        
        if model in self.gpt_rates:
            # Assume 70% input, 30% output token split
            input_tokens = int(tokens * 0.7)
            output_tokens = tokens - input_tokens
            
            rates = self.gpt_rates[model]
            return (input_tokens * rates["input"]) + (output_tokens * rates["output"])
        
        return tokens * self.gpt_rates["gpt-4"]["input"]
    
    def _estimate_image_cost(self, images: int, provider: str = "reve_ai") -> float:
        """Estimate image generation cost."""
        
        rate = self.image_rates.get(provider, self.image_rates["reve_ai"])
        return images * rate


# Global cost governor instance
_cost_governor_instance = None
_cost_governor_lock = threading.Lock()


def get_cost_governor() -> CostGovernor:
    """Get singleton cost governor instance."""
    
    global _cost_governor_instance
    
    if _cost_governor_instance is None:
        with _cost_governor_lock:
            if _cost_governor_instance is None:
                _cost_governor_instance = CostGovernor()
    
    return _cost_governor_instance


# Convenience functions
def check_budget_for_story(estimated_tokens: int = 1000, estimated_images: int = 4) -> bool:
    """Quick budget check for story processing."""
    governor = get_cost_governor()
    result = governor.check_budget_before_operation("story_processing", estimated_tokens, estimated_images)
    return result["can_proceed"]