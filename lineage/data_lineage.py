"""Data lineage tracking for reproducibility."""

from typing import Dict, List, Optional, Any
from datetime import datetime

from ..utils.logger import get_logger

logger = get_logger("gmip.lineage.data_lineage")


class DataLineage:
    """Track data sources and transformations."""
    
    def __init__(self) -> None:
        """Initialize data lineage tracker."""
        self.lineage_records: List[Dict[str, Any]] = []
        logger.info("Initialized DataLineage")
    
    def record_source(
        self,
        mutation: str,
        source_database: str,
        retrieval_date: str,
        version: str
    ) -> Dict[str, Any]:
        """Record data source attribution.
        
        Args:
            mutation: Mutation identifier
            source_database: Source database name
            retrieval_date: When data was retrieved
            version: Database version
        
        Returns:
            Source attribution record
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "mutation": mutation,
            "source_database": source_database,
            "retrieval_date": retrieval_date,
            "version": version,
        }
        
        self.lineage_records.append(record)
        return record
    
    def record_transformation(
        self,
        mutation: str,
        transformation_type: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Record data transformation.
        
        Args:
            mutation: Mutation identifier
            transformation_type: Type of transformation
            input_data: Input to transformation
            output_data: Output of transformation
        
        Returns:
            Transformation record
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "mutation": mutation,
            "transformation_type": transformation_type,
            "input": input_data,
            "output": output_data,
        }
        
        self.lineage_records.append(record)
        return record
    
    def get_lineage(self, mutation: str) -> List[Dict[str, Any]]:
        """Get complete lineage for a mutation.
        
        Args:
            mutation: Mutation identifier
        
        Returns:
            List of lineage records
        """
        return [r for r in self.lineage_records if r["mutation"] == mutation]
