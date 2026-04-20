"""Model versioning and registry."""

from typing import Dict, Optional
import json
from pathlib import Path
from datetime import datetime

from ..utils.logger import get_logger
from ..utils.config import config

logger = get_logger("gmip.versioning.model_versioning")


class ModelRegistry:
    """Model version tracking and management."""
    
    def __init__(self, registry_dir: Optional[Path] = None) -> None:
        """Initialize model registry.
        
        Args:
            registry_dir: Directory for model registry
        """
        self.registry_dir = registry_dir or config.paths.model_dir / "registry"
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.registry_dir / "model_registry.json"
        
        self._load_registry()
        logger.info(f"Initialized ModelRegistry at {self.registry_dir}")
    
    def _load_registry(self) -> None:
        """Load model registry."""
        if self.registry_file.exists():
            with open(self.registry_file, "r") as f:
                self.registry = json.load(f)
        else:
            self.registry = {"models": []}
    
    def register_model(
        self,
        name: str,
        version: str,
        checkpoint_path: str,
        metadata: Dict
    ) -> Dict:
        """Register a new model version.
        
        Args:
            name: Model name
            version: Version string
            checkpoint_path: Path to model checkpoint
            metadata: Additional metadata
        
        Returns:
            Registration record
        """
        record = {
            "name": name,
            "version": version,
            "checkpoint_path": checkpoint_path,
            "registered_at": datetime.utcnow().isoformat(),
            "metadata": metadata,
        }
        
        self.registry["models"].append(record)
        self._save_registry()
        
        logger.info(f"Registered model {name} v{version}")
        return record
    
    def _save_registry(self) -> None:
        """Save registry to file."""
        with open(self.registry_file, "w") as f:
            json.dump(self.registry, f, indent=2)
    
    def get_latest_version(self, model_name: str) -> Optional[Dict]:
        """Get latest version of a model.
        
        Args:
            model_name: Model name
        
        Returns:
            Latest model record or None
        """
        models = [m for m in self.registry.get("models", []) if m["name"] == model_name]
        return models[-1] if models else None
