"""Configuration management for GMIP.

Handles all configuration parameters including model paths,
API settings, thresholds, and environment-specific settings.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ModelConfig:
    """Model configuration."""
    model_name: str = "mutation_predictor_v2"
    model_version: str = "2.0.0"
    model_dir: Path = Path(__file__).parent.parent / "models" / "checkpoints"
    embedding_dim: int = 64
    hidden_dim: int = 128
    num_layers: int = 3
    dropout: float = 0.2
    learning_rate: float = 0.001
    batch_size: int = 32
    epochs: int = 100
    device: str = "cuda"  # Will be overridden by actual device availability


@dataclass
class PathConfig:
    """Path configuration."""
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = Path(__file__).parent.parent / "data"
    model_dir: Path = Path(__file__).parent.parent / "models"
    feedback_dir: Path = Path(__file__).parent.parent / "feedback"
    audit_dir: Path = Path(__file__).parent.parent / "audit"
    logs_dir: Path = Path(__file__).parent.parent / "logs"
    cache_dir: Path = Path(__file__).parent.parent / ".cache"
    
    def __post_init__(self) -> None:
        """Create directories if they don't exist."""
        for path in [self.logs_dir, self.feedback_dir, self.audit_dir, self.cache_dir]:
            path.mkdir(parents=True, exist_ok=True)


@dataclass
class APIConfig:
    """API configuration."""
    host: str = os.getenv("GMIP_API_HOST", "0.0.0.0")
    port: int = int(os.getenv("GMIP_API_PORT", "8000"))
    reload: bool = os.getenv("GMIP_RELOAD", "true").lower() == "true"
    log_level: str = os.getenv("GMIP_LOG_LEVEL", "INFO")
    workers: int = int(os.getenv("GMIP_WORKERS", "4"))
    timeout: int = 300  # seconds


@dataclass
class ThresholdConfig:
    """Clinical thresholds for decision-making."""
    pathogenicity_threshold_high: float = 0.7
    pathogenicity_threshold_medium: float = 0.4
    confidence_threshold_min: float = 0.6
    confidence_threshold_high: float = 0.85
    concept_drift_threshold: float = 0.80  # Alert if accuracy < 80%
    feedback_batch_size: int = 10  # Retraining trigger


@dataclass
class ScoringConfig:
    """Multi-factor scoring weights."""
    weight_pathogenicity: float = 0.35
    weight_expression: float = 0.25
    weight_pathway: float = 0.20
    weight_conservation: float = 0.15
    weight_clinical: float = 0.05
    
    def __post_init__(self) -> None:
        """Validate weights sum to 1.0."""
        total = (self.weight_pathogenicity + self.weight_expression + 
                self.weight_pathway + self.weight_conservation + self.weight_clinical)
        assert abs(total - 1.0) < 0.001, "Weights must sum to 1.0"


class Config:
    """Master configuration class."""
    
    def __init__(self) -> None:
        """Initialize all sub-configurations."""
        self.model = ModelConfig()
        self.paths = PathConfig()
        self.api = APIConfig()
        self.thresholds = ThresholdConfig()
        self.scoring = ScoringConfig()
        
        # System metadata
        self.gmip_version = "2.0.0"
        self.pharma_grade = True
        self.enterprise_ready = True
    
    def to_dict(self) -> dict:
        """Convert config to dictionary."""
        return {
            "model": self.model.__dict__,
            "paths": {k: str(v) for k, v in self.paths.__dict__.items()},
            "api": self.api.__dict__,
            "thresholds": self.thresholds.__dict__,
            "scoring": self.scoring.__dict__,
            "gmip_version": self.gmip_version,
        }


# Global config instance
config = Config()
