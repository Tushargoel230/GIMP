"""Enterprise traceability engine for audit trails."""

import json
import uuid
from pathlib import Path
from typing import Dict, Optional, Any
from datetime import datetime

from ..utils.logger import get_logger
from ..utils.config import config

logger = get_logger("gmip.traceability.trace_engine")


class TraceEngine:
    """Manages audit trails and traceability for all analyses."""
    
    def __init__(self, trace_dir: Optional[Path] = None) -> None:
        """Initialize trace engine.
        
        Args:
            trace_dir: Directory for trace files
        """
        self.trace_dir = trace_dir or config.paths.logs_dir / "traces"
        self.trace_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized TraceEngine with storage at {self.trace_dir}")
    
    def create_trace(
        self,
        mutation: str,
        model_version: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        pipeline_steps: list
    ) -> str:
        """Create immutable audit trail for analysis.
        
        Args:
            mutation: Mutation analyzed
            model_version: Model version used
            input_data: Input to analysis
            output_data: Output of analysis
            pipeline_steps: List of pipeline steps executed
        
        Returns:
            Trace ID
        """
        trace_id = f"trace_{uuid.uuid4().hex[:12]}"
        
        trace_record = {
            "trace_id": trace_id,
            "timestamp": datetime.utcnow().isoformat(),
            "mutation": mutation,
            "model_version": model_version,
            "input": input_data,
            "output": output_data,
            "pipeline_steps": pipeline_steps,
            "immutable": True,
        }
        
        # Write trace file (immutable)
        trace_file = self.trace_dir / f"{trace_id}.json"
        try:
            with open(trace_file, "w") as f:
                json.dump(trace_record, f, indent=2)
            trace_file.chmod(0o444)  # Read-only
            
            logger.info(f"Created trace {trace_id} for {mutation}")
            return trace_id
        
        except Exception as e:
            logger.error(f"Failed to create trace: {e}")
            return ""
    
    def get_trace(self, trace_id: str) -> Optional[Dict]:
        """Retrieve trace record.
        
        Args:
            trace_id: Trace ID
        
        Returns:
            Trace record or None
        """
        trace_file = self.trace_dir / f"{trace_id}.json"
        
        try:
            with open(trace_file, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load trace {trace_id}: {e}")
            return None
