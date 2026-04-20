"""Result aggregation and post-processing."""

from typing import Dict, List
from datetime import datetime

from ..utils.logger import get_logger

logger = get_logger("gmip.workflow.result_aggregator")


class ResultAggregator:
    """Aggregates and post-processes analysis results."""
    
    def __init__(self) -> None:
        """Initialize result aggregator."""
        logger.info("Initialized ResultAggregator")
    
    def aggregate_batch_results(self, analyses: List[Dict]) -> Dict:
        """Aggregate batch analysis results.
        
        Args:
            analyses: List of individual analyses
        
        Returns:
            Aggregated result dictionary
        """
        valid_analyses = [a for a in analyses if a.get("valid")]
        
        # Calculate summary statistics
        pathogenicity_scores = [
            a["prediction"]["pathogenicity"]
            for a in valid_analyses
            if "prediction" in a
        ]
        
        summary = {
            "total_input": len(analyses),
            "valid_analyses": len(valid_analyses),
            "errors": len(analyses) - len(valid_analyses),
            "statistics": self._calculate_statistics(pathogenicity_scores),
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        return {
            "analyses": valid_analyses,
            "summary": summary,
        }
    
    def _calculate_statistics(self, scores: List[float]) -> Dict:
        """Calculate statistics over scores.
        
        Args:
            scores: List of scores
        
        Returns:
            Statistics dictionary
        """
        if not scores:
            return {}
        
        import statistics
        
        return {
            "min": min(scores),
            "max": max(scores),
            "mean": statistics.mean(scores),
            "median": statistics.median(scores),
            "stdev": statistics.stdev(scores) if len(scores) > 1 else 0,
        }
    
    def format_export(
        self,
        results: Dict,
        format_type: str = "json"
    ) -> str:
        """Format results for export.
        
        Args:
            results: Results to export
            format_type: Format ('json', 'csv', 'tsv')
        
        Returns:
            Formatted string
        """
        import json
        import csv
        from io import StringIO
        
        if format_type == "json":
            return json.dumps(results, indent=2)
        
        elif format_type == "csv":
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow([
                "mutation", "gene", "pathogenicity", "composite_score",
                "confidence", "disease"
            ])
            
            # Write data
            for analysis in results.get("analyses", []):
                for disease in analysis.get("diseases", [{"disease": "N/A"}]):
                    writer.writerow([
                        analysis.get("mutation"),
                        analysis.get("gene"),
                        analysis.get("prediction", {}).get("pathogenicity"),
                        analysis.get("prediction", {}).get("composite_score"),
                        analysis.get("prediction", {}).get("confidence"),
                        disease.get("disease"),
                    ])
            
            return output.getvalue()
        
        else:
            return json.dumps(results, indent=2)
