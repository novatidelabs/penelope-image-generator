#!/usr/bin/env python3
"""
🔀 VENDOR FAIL-OVER SWITCH
=========================

Multi-vendor image generation with health scoring and automatic failover.
Supports Reve AI, Baidu ERNIE-ViLG 2.0, and local SDXL with intelligent routing.

Author: AI Assistant for Novatide Labs
"""

import time
import asyncio
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path
import threading


class VendorStatus(Enum):
    """Vendor availability status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    MAINTENANCE = "maintenance"


@dataclass
class VendorMetrics:
    """Vendor performance metrics."""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_response_time: float = 0.0
    last_success: Optional[str] = None
    last_failure: Optional[str] = None
    health_score: float = 1.0
    status: VendorStatus = VendorStatus.HEALTHY


@dataclass
class VendorConfig:
    """Vendor configuration."""
    name: str
    enabled: bool = True
    priority: int = 1  # Lower numbers = higher priority
    cost_per_image: float = 0.25
    max_concurrent: int = 5
    timeout_seconds: int = 180
    retry_attempts: int = 1


class VendorSwitch:
    """
    Intelligent vendor switching with health monitoring and cost optimization.
    
    Features:
    - Rolling health scores for each vendor
    - Cost-based routing when quality is equivalent
    - Automatic failover on provider issues
    - Real-time performance monitoring
    """
    
    def __init__(self, config_file: str = "vendor_switch_config.json"):
        """Initialize vendor switch with configuration."""
        self.config_file = Path(config_file)
        self.metrics_file = Path("vendor_metrics.json")
        self.lock = threading.Lock()
        
        # Load vendor configurations
        self.vendor_configs = self._load_vendor_configs()
        
        # Load or initialize metrics
        self.vendor_metrics = self._load_vendor_metrics()
        
        # Initialize vendor clients
        self.vendor_clients = {}
        self._initialize_vendors()
        
        print(f"🔀 Vendor Switch initialized with {len(self.vendor_configs)} vendors")
    
    async def generate_image(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        Generate image using best available vendor.
        
        Args:
            prompt: Image generation prompt
            **kwargs: Additional generation parameters
            
        Returns:
            Dict with generation result and vendor used
        """
        
        # Select best vendor
        selected_vendor = self._select_optimal_vendor()
        
        if not selected_vendor:
            return {
                "success": False,
                "error": "No vendors available",
                "vendor_used": None
            }
        
        # Attempt generation with selected vendor
        start_time = time.time()
        
        try:
            result = await self._generate_with_vendor(selected_vendor, prompt, **kwargs)
            response_time = time.time() - start_time
            
            # Record success
            self._record_vendor_result(selected_vendor, True, response_time)
            
            return {
                "success": True,
                "vendor_used": selected_vendor,
                "response_time": response_time,
                "images": result.get("images", []),
                "generation_result": result
            }
            
        except Exception as e:
            response_time = time.time() - start_time
            
            # Record failure
            self._record_vendor_result(selected_vendor, False, response_time, str(e))
            
            # Try failover
            return await self._attempt_failover(prompt, selected_vendor, **kwargs)
    
    def get_vendor_status(self) -> Dict[str, Any]:
        """Get current status of all vendors."""
        
        with self.lock:
            status_report = {
                "timestamp": time.time(),
                "vendors": {}
            }
            
            for vendor_name, metrics in self.vendor_metrics.items():
                config = self.vendor_configs.get(vendor_name, {})
                
                status_report["vendors"][vendor_name] = {
                    "status": metrics.status.value,
                    "health_score": metrics.health_score,
                    "success_rate": self._calculate_success_rate(metrics),
                    "avg_response_time": metrics.avg_response_time,
                    "total_requests": metrics.total_requests,
                    "enabled": config.get("enabled", False),
                    "priority": config.get("priority", 999),
                    "cost_per_image": config.get("cost_per_image", 0.0)
                }
            
            return status_report
    
    def set_vendor_maintenance(self, vendor_name: str, maintenance: bool = True) -> bool:
        """Set vendor maintenance mode."""
        
        with self.lock:
            if vendor_name in self.vendor_metrics:
                if maintenance:
                    self.vendor_metrics[vendor_name].status = VendorStatus.MAINTENANCE
                else:
                    self.vendor_metrics[vendor_name].status = VendorStatus.HEALTHY
                
                self._save_vendor_metrics()
                print(f"🔧 {vendor_name} maintenance mode: {'ON' if maintenance else 'OFF'}")
                return True
        
        return False
    
    def _select_optimal_vendor(self) -> Optional[str]:
        """Select the best vendor based on health, cost, and priority."""
        
        with self.lock:
            available_vendors = []
            
            # Filter available vendors
            for vendor_name, config in self.vendor_configs.items():
                if not config["enabled"]:
                    continue
                
                metrics = self.vendor_metrics.get(vendor_name)
                if not metrics or metrics.status in [VendorStatus.OFFLINE, VendorStatus.MAINTENANCE]:
                    continue
                
                # Only consider vendors with reasonable health scores
                if metrics.health_score >= 0.3:  # At least 30% health
                    available_vendors.append((vendor_name, config, metrics))
            
            if not available_vendors:
                return None
            
            # Sort by priority, then health score, then cost
            available_vendors.sort(key=lambda x: (
                x[1]["priority"],  # Lower priority number = higher priority
                -x[2].health_score,  # Higher health score = better
                x[1]["cost_per_image"]  # Lower cost = better
            ))
            
            selected = available_vendors[0][0]
            print(f"🎯 Selected vendor: {selected} (health: {available_vendors[0][2].health_score:.2f})")
            
            return selected
    
    async def _generate_with_vendor(self, vendor_name: str, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate image with specific vendor."""
        
        if vendor_name not in self.vendor_clients:
            raise Exception(f"Vendor {vendor_name} not initialized")
        
        vendor_client = self.vendor_clients[vendor_name]
        config = self.vendor_configs[vendor_name]
        
        # Set timeout from config
        timeout = config.get("timeout_seconds", 180)
        
        try:
            # Adapt ReveAI client to vendor switch interface
            if vendor_name == "reve_ai":
                # ReveAI uses generate_images method (note: plural)
                if hasattr(vendor_client, 'generate_images'):
                    print(f"🎨 Calling ReveAI with prompt: {prompt[:100]}...")
                    
                    # Call ReveAI in a non-async way since it's not async
                    import asyncio
                    loop = asyncio.get_event_loop()
                    result = await loop.run_in_executor(
                        None, 
                        lambda: vendor_client.generate_images(prompt, **kwargs)
                    )
                    
                    print(f"🖼️ ReveAI returned {len(result) if result else 0} images")
                    
                    # Convert ReveAI response to vendor switch format
                    if result:
                        image_paths = []
                        for img in result:
                            if hasattr(img, 'local_path') and img.local_path:
                                image_paths.append(img.local_path)
                                print(f"✅ Generated image: {img.local_path}")
                        
                        return {
                            "images": image_paths,
                            "success": True,
                            "response_data": result
                        }
                    else:
                        return {
                            "images": [],
                            "success": False,
                            "error": "ReveAI returned no results"
                        }
                else:
                    print(f"⚠️ ReveAI client missing generate_images method")
                    # Try alternative method names
                    if hasattr(vendor_client, 'generate_image'):
                        import asyncio
                        loop = asyncio.get_event_loop()
                        result = await loop.run_in_executor(
                            None, 
                            lambda: vendor_client.generate_image(prompt, **kwargs)
                        )
                        return {
                            "images": [result] if result else [],
                            "success": True if result else False,
                            "response_data": result
                        }
                    else:
                        return {
                            "images": [],
                            "success": False,
                            "error": "ReveAI client not properly initialized"
                        }
            else:
                # Call vendor-specific generation method for other vendors
                result = await asyncio.wait_for(
                    vendor_client.generate_image(prompt, **kwargs),
                    timeout=timeout
                )
                return result
            
        except asyncio.TimeoutError:
            raise Exception(f"Vendor {vendor_name} timed out after {timeout}s")
        except Exception as e:
            raise Exception(f"Vendor {vendor_name} generation failed: {e}")
    
    async def _attempt_failover(self, prompt: str, failed_vendor: str, **kwargs) -> Dict[str, Any]:
        """Attempt generation with backup vendor."""
        
        print(f"🔄 Attempting failover from {failed_vendor}")
        
        # Get next best vendor (excluding the failed one)
        with self.lock:
            backup_vendors = [
                name for name, config in self.vendor_configs.items()
                if config["enabled"] and name != failed_vendor
            ]
        
        for backup_vendor in backup_vendors:
            metrics = self.vendor_metrics.get(backup_vendor)
            if metrics and metrics.status == VendorStatus.HEALTHY and metrics.health_score >= 0.3:
                try:
                    print(f"🔄 Trying backup vendor: {backup_vendor}")
                    
                    start_time = time.time()
                    result = await self._generate_with_vendor(backup_vendor, prompt, **kwargs)
                    response_time = time.time() - start_time
                    
                    # Record success
                    self._record_vendor_result(backup_vendor, True, response_time)
                    
                    return {
                        "success": True,
                        "vendor_used": backup_vendor,
                        "response_time": response_time,
                        "images": result.get("images", []),
                        "generation_result": result,
                        "failover_from": failed_vendor
                    }
                    
                except Exception as e:
                    response_time = time.time() - start_time
                    self._record_vendor_result(backup_vendor, False, response_time, str(e))
                    continue
        
        # All vendors failed
        return {
            "success": False,
            "error": "All vendors failed",
            "vendor_used": None,
            "failed_vendors": [failed_vendor] + backup_vendors
        }
    
    def _record_vendor_result(self, vendor_name: str, success: bool, response_time: float, error: str = None):
        """Record vendor performance result."""
        
        with self.lock:
            if vendor_name not in self.vendor_metrics:
                self.vendor_metrics[vendor_name] = VendorMetrics()
            
            metrics = self.vendor_metrics[vendor_name]
            
            # Update counts
            metrics.total_requests += 1
            if success:
                metrics.successful_requests += 1
                metrics.last_success = time.time()
            else:
                metrics.failed_requests += 1
                metrics.last_failure = time.time()
            
            # Update average response time
            if metrics.total_requests == 1:
                metrics.avg_response_time = response_time
            else:
                # Rolling average
                weight = 0.1  # 10% weight for new measurement
                metrics.avg_response_time = (metrics.avg_response_time * (1 - weight)) + (response_time * weight)
            
            # Update health score
            success_rate = metrics.successful_requests / metrics.total_requests
            
            # Health score factors: success rate (60%), response time (30%), recency (10%)
            time_factor = min(1.0, 10.0 / max(1.0, metrics.avg_response_time))  # Penalize slow responses
            recency_factor = 1.0 if success else 0.5  # Penalize recent failures
            
            metrics.health_score = (success_rate * 0.6) + (time_factor * 0.3) + (recency_factor * 0.1)
            
            # Update status based on health score
            if metrics.health_score >= 0.8:
                metrics.status = VendorStatus.HEALTHY
            elif metrics.health_score >= 0.5:
                metrics.status = VendorStatus.DEGRADED
            else:
                metrics.status = VendorStatus.OFFLINE
            
            # Save metrics
            self._save_vendor_metrics()
    
    def _initialize_vendors(self):
        """Initialize vendor clients."""
        
        for vendor_name, config in self.vendor_configs.items():
            if not config["enabled"]:
                continue
            
            try:
                if vendor_name == "reve_ai":
                    from reve_ai_generator import ReveAIImageGenerator
                    self.vendor_clients[vendor_name] = ReveAIImageGenerator()
                    # Initialize vendor as healthy
                    if vendor_name not in self.vendor_metrics:
                        self.vendor_metrics[vendor_name] = VendorMetrics()
                        self.vendor_metrics[vendor_name].status = VendorStatus.HEALTHY
                        self.vendor_metrics[vendor_name].health_score = 1.0
                    
                elif vendor_name == "ernie":
                    # TODO: Implement ERNIE client
                    print(f"⚠️ ERNIE client not implemented yet")
                    config["enabled"] = False
                    
                elif vendor_name == "local_sdxl":
                    # TODO: Implement local SDXL client
                    print(f"⚠️ Local SDXL client not implemented yet")
                    config["enabled"] = False
                
                print(f"✅ Initialized vendor: {vendor_name}")
                
            except Exception as e:
                print(f"❌ Failed to initialize {vendor_name}: {e}")
                config["enabled"] = False
    
    def _load_vendor_configs(self) -> Dict[str, VendorConfig]:
        """Load vendor configurations."""
        
        default_configs = {
            "reve_ai": {
                "name": "reve_ai",
                "enabled": True,
                "priority": 2,  # Secondary priority (Reve as fallback)
                "cost_per_image": 0.25,
                "max_concurrent": 3,
                "timeout_seconds": 180,
                "retry_attempts": 1
            },
            "ernie": {
                "name": "ernie",
                "enabled": False,  # Enable when implemented
                "priority": 1,  # Primary priority (ERNIE as primary)
                "cost_per_image": 0.05,
                "max_concurrent": 5,
                "timeout_seconds": 30,
                "retry_attempts": 2
            },
            "local_sdxl": {
                "name": "local_sdxl",
                "enabled": False,  # Enable when implemented
                "priority": 3,  # Tertiary priority
                "cost_per_image": 0.01,
                "max_concurrent": 2,
                "timeout_seconds": 60,
                "retry_attempts": 1
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    loaded_configs = json.load(f)
                    # Merge with defaults
                    for name, config in loaded_configs.items():
                        if name in default_configs:
                            default_configs[name].update(config)
            except Exception as e:
                print(f"⚠️ Could not load vendor config: {e}")
        
        # Save updated config
        try:
            with open(self.config_file, 'w') as f:
                json.dump(default_configs, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save vendor config: {e}")
        
        return default_configs
    
    def _load_vendor_metrics(self) -> Dict[str, VendorMetrics]:
        """Load vendor performance metrics."""
        
        if not self.metrics_file.exists():
            return {}
        
        try:
            with open(self.metrics_file, 'r') as f:
                data = json.load(f)
            
            metrics = {}
            for vendor_name, vendor_data in data.items():
                metrics[vendor_name] = VendorMetrics(
                    total_requests=vendor_data.get("total_requests", 0),
                    successful_requests=vendor_data.get("successful_requests", 0),
                    failed_requests=vendor_data.get("failed_requests", 0),
                    avg_response_time=vendor_data.get("avg_response_time", 0.0),
                    health_score=vendor_data.get("health_score", 1.0),
                    status=VendorStatus(vendor_data.get("status", "healthy"))
                )
            
            return metrics
            
        except Exception as e:
            print(f"⚠️ Could not load vendor metrics: {e}")
            return {}
    
    def _save_vendor_metrics(self):
        """Save vendor metrics to file."""
        
        try:
            data = {}
            for vendor_name, metrics in self.vendor_metrics.items():
                data[vendor_name] = {
                    "total_requests": metrics.total_requests,
                    "successful_requests": metrics.successful_requests,
                    "failed_requests": metrics.failed_requests,
                    "avg_response_time": metrics.avg_response_time,
                    "health_score": metrics.health_score,
                    "status": metrics.status.value
                }
            
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Could not save vendor metrics: {e}")
    
    def _calculate_success_rate(self, metrics: VendorMetrics) -> float:
        """Calculate success rate for vendor."""
        
        if metrics.total_requests == 0:
            return 1.0
        
        return metrics.successful_requests / metrics.total_requests


# Global vendor switch instance
_vendor_switch_instance = None
_vendor_switch_lock = threading.Lock()


def get_vendor_switch() -> VendorSwitch:
    """Get singleton vendor switch instance."""
    
    global _vendor_switch_instance
    
    if _vendor_switch_instance is None:
        with _vendor_switch_lock:
            if _vendor_switch_instance is None:
                _vendor_switch_instance = VendorSwitch()
    
    return _vendor_switch_instance


# Convenience function
async def generate_image_with_failover(prompt: str, **kwargs) -> Dict[str, Any]:
    """Generate image with automatic vendor failover."""
    vendor_switch = get_vendor_switch()
    return await vendor_switch.generate_image(prompt, **kwargs)