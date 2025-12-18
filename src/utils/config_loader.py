import os
from typing import Any, Dict
import yaml

def load_config(path: str) -> Dict[str, Any]:
    """Load and validate YAML configuration file.
    
    Args:
        path: Path to config.yaml file
        
    Returns:
        Dictionary containing configuration
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config format is invalid
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Configuration file not found: {path}")
    
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ValueError(f"Failed to parse YAML config: {e}")
    
    if not isinstance(cfg, dict):
        raise ValueError("Invalid config.yaml (expected a YAML dict).")
    
    # Validate required sections
    required_sections = ["paths", "preprocessing", "ocr"]
    missing = [s for s in required_sections if s not in cfg]
    if missing:
        raise ValueError(f"Config missing required sections: {missing}")
    
    return cfg
