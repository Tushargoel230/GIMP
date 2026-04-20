"""Pipeline manager for workflow orchestration."""

from typing import Dict, List, Optional
from enum import Enum
import json
from pathlib import Path

from ..utils.logger import get_logger
from ..utils.config import config

logger = get_logger("gmip.workflow.pipeline_manager")


class WorkflowStatus(str, Enum):
    """Workflow status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowCheckpoint:
    """Checkpoint for workflow recovery."""
    
    def __init__(self, name: str, data: Dict, status: str = "complete") -> None:
        """Store checkpoint."""
        self.name = name
        self.data = data
        self.status = status


class PipelineManager:
    """Manages workflow execution with checkpointing and recovery."""
    
    def __init__(self, checkpoint_dir: Optional[Path] = None) -> None:
        """Initialize pipeline manager.
        
        Args:
            checkpoint_dir: Directory for checkpoints
        """
        self.checkpoint_dir = checkpoint_dir or config.paths.cache_dir / "checkpoints"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoints: List[WorkflowCheckpoint] = []
        
        logger.info(f"Initialized PipelineManager with checkpoints at {self.checkpoint_dir}")
    
    def create_checkpoint(self, name: str, data: Dict) -> WorkflowCheckpoint:
        """Create workflow checkpoint.
        
        Args:
            name: Checkpoint name
            data: Data to checkpoint
        
        Returns:
            Checkpoint object
        """
        checkpoint = WorkflowCheckpoint(name, data)
        self.checkpoints.append(checkpoint)
        
        # Save to file
        checkpoint_file = self.checkpoint_dir / f"{name}.json"
        try:
            with open(checkpoint_file, "w") as f:
                json.dump(data, f, indent=2)
            logger.info(f"Created checkpoint: {name}")
        except Exception as e:
            logger.error(f"Failed to save checkpoint {name}: {e}")
        
        return checkpoint
    
    def load_checkpoint(self, name: str) -> Optional[Dict]:
        """Load checkpoint from file.
        
        Args:
            name: Checkpoint name
        
        Returns:
            Checkpoint data or None
        """
        checkpoint_file = self.checkpoint_dir / f"{name}.json"
        
        try:
            with open(checkpoint_file, "r") as f:
                data = json.load(f)
            logger.info(f"Loaded checkpoint: {name}")
            return data
        except Exception as e:
            logger.warning(f"Failed to load checkpoint {name}: {e}")
            return None
    
    def list_checkpoints(self) -> List[str]:
        """List all available checkpoints."""
        return [f.stem for f in self.checkpoint_dir.glob("*.json")]
