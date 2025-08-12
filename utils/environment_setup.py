"""
🔧 ENVIRONMENT SETUP
===================

Handles environment initialization, cleanup, and system preparation
for the top story visual generation pipeline.

Author: AI Assistant for Novatide Labs
"""

import os
import shutil
from pathlib import Path
from typing import List
import tempfile


def setup_environment():
    """
    Set up the environment for pipeline execution.
    Creates necessary directories and sets up required paths.
    """
    print("⚙️ Setting up pipeline environment...")
    
    # Create required directories
    required_dirs = [
        "data/top_stories",
        "data/outputs", 
        "data/logs",
        "domains",
        "agents",
        "utils",
        "tests"
    ]
    
    for dir_path in required_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"   📁 Created directory: {dir_path}")
    
    # Set environment variables for output directory
    os.environ['OUTPUT_DIRECTORY'] = 'data/outputs'
    
    # Ensure log directory permissions
    log_dir = Path("data/logs")
    if log_dir.exists():
        os.chmod(log_dir, 0o755)
    
    print("✅ Environment setup complete")


def clean_previous_runs():
    """
    Clean up data from previous pipeline runs.
    Removes temporary files, old logs, and cached data.
    """
    print("🧹 Cleaning previous execution data...")
    
    # Directories to clean
    cleanup_dirs = [
        "data/outputs",
        "data/logs", 
        "__pycache__",
        ".pytest_cache"
    ]
    
    # Files to clean
    cleanup_files = [
        "*.pyc",
        "*.pyo", 
        "*.log",
        ".coverage"
    ]
    
    # Clean directories
    for dir_path in cleanup_dirs:
        dir_obj = Path(dir_path)
        if dir_obj.exists() and dir_obj.is_dir():
            try:
                # Only clean contents, not the directory itself
                for item in dir_obj.iterdir():
                    if item.is_file():
                        item.unlink()
                        print(f"   🗑️ Removed file: {item}")
                    elif item.is_dir():
                        shutil.rmtree(item)
                        print(f"   🗑️ Removed directory: {item}")
            except PermissionError as e:
                print(f"   ⚠️ Cannot clean {dir_path}: {e}")
    
    # Clean specific file patterns
    for pattern in cleanup_files:
        for file_path in Path(".").rglob(pattern):
            try:
                if file_path.is_file():
                    file_path.unlink()
                    print(f"   🗑️ Removed: {file_path}")
            except PermissionError as e:
                print(f"   ⚠️ Cannot remove {file_path}: {e}")
    
    # Clean temporary directories
    temp_dirs = [
        "tmp",
        "temp", 
        ".tmp"
    ]
    
    for temp_dir in temp_dirs:
        temp_path = Path(temp_dir)
        if temp_path.exists():
            try:
                shutil.rmtree(temp_path)
                print(f"   🗑️ Removed temp directory: {temp_dir}")
            except PermissionError as e:
                print(f"   ⚠️ Cannot remove {temp_dir}: {e}")
    
    print("✅ Cleanup complete")


def validate_environment() -> bool:
    """
    Validate that the environment is properly set up.
    
    Returns:
        bool: True if environment is valid, False otherwise
    """
    print("🔍 Validating environment...")
    
    validation_errors = []
    
    # Check required directories
    required_dirs = [
        "data/top_stories",
        "data/outputs",
        "data/logs"
    ]
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            validation_errors.append(f"Missing required directory: {dir_path}")
    
    # Check write permissions
    writable_dirs = [
        "data/outputs",
        "data/logs"
    ]
    
    for dir_path in writable_dirs:
        dir_obj = Path(dir_path)
        if dir_obj.exists():
            try:
                # Test write permission
                test_file = dir_obj / "test_write.tmp"
                test_file.write_text("test")
                test_file.unlink()
            except PermissionError:
                validation_errors.append(f"No write permission for: {dir_path}")
    
    # Check configuration file
    config_files = ["config.env", "env_config.yaml"]
    config_found = False
    
    for config_file in config_files:
        if Path(config_file).exists():
            config_found = True
            break
    
    if not config_found:
        validation_errors.append("No configuration file found (config.env or env_config.yaml)")
    
    # Report validation results
    if validation_errors:
        print("❌ Environment validation failed:")
        for error in validation_errors:
            print(f"   ⚠️ {error}")
        return False
    else:
        print("✅ Environment validation passed")
        return True


def setup_test_environment():
    """Set up environment specifically for testing."""
    print("🧪 Setting up test environment...")
    
    # Create test directories
    test_dirs = [
        "tests/data/sample_stories",
        "tests/outputs",
        "tests/logs"
    ]
    
    for dir_path in test_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Create sample test story
    sample_story = """
# Bitcoin Reaches New Heights

Bitcoin has surged to new all-time highs following increased institutional adoption.
The cryptocurrency reached $75,000 for the first time, driven by strong demand
from corporate treasuries and ETF inflows.

Market analysts suggest this trend could continue as more companies add Bitcoin
to their balance sheets as a hedge against inflation.

Key metrics:
- Price: $75,000 (+15% in 24h)
- Market Cap: $1.4 trillion
- Trading Volume: $45 billion
    """.strip()
    
    sample_file = Path("tests/data/sample_stories/bitcoin_ath.txt")
    sample_file.write_text(sample_story)
    
    print("✅ Test environment setup complete")


def get_system_info() -> dict:
    """Get system information for diagnostics."""
    return {
        "python_version": os.sys.version,
        "platform": os.name,
        "working_directory": os.getcwd(),
        "temp_directory": tempfile.gettempdir(),
        "environment_variables": {
            "OUTPUT_DIRECTORY": os.getenv("OUTPUT_DIRECTORY", "Not set"),
            "OPENAI_API_KEY": "Set" if os.getenv("OPENAI_API_KEY") else "Not set",
            "REVE_EMAIL": "Set" if os.getenv("REVE_EMAIL") else "Not set"
        }
    }


if __name__ == "__main__":
    # Run setup when executed directly
    print("🔧 ENVIRONMENT SETUP UTILITY")
    print("="*40)
    
    clean_previous_runs()
    setup_environment()
    
    if validate_environment():
        print("\n🎉 Environment is ready for pipeline execution!")
    else:
        print("\n❌ Environment setup failed. Please fix the issues above.")
        exit(1) 