"""Pipeline service for end-to-end analysis workflows."""

from typing import Dict, List, Optional
from datetime import datetime

from ..utils.logger import get_logger
from .intelligence_engine import IntelligenceEngine

logger = get_logger("gmip.services.pipeline")


class AnalysisPipeline:
    """End-to-end analysis pipeline orchestrator."""
    
    def __init__(self) -> None:
        """Initialize pipeline."""
        self.engine = IntelligenceEngine()
        logger.info("Initialized AnalysisPipeline")
    
    def run_single_mutation_workflow(
        self,
        mutation: str,
        output_format: str = "json"
    ) -> Dict:
        """Run complete workflow for single mutation.
        
        Args:
            mutation: Mutation string
            output_format: Output format ('json', 'dict')
        
        Returns:
            Complete analysis output
        """
        logger.info(f"Starting single mutation workflow for {mutation}")
        
        result = self.engine.analyze_single(mutation, include_experiments=True)
        
        return self._format_output(result, output_format)
    
    def run_batch_workflow(
        self,
        mutations: List[str],
        prioritize: bool = True,
        output_format: str = "json"
    ) -> Dict:
        """Run complete workflow for batch of mutations.
        
        Args:
            mutations: List of mutations
            prioritize: Whether to prioritize mutations
            output_format: Output format
        
        Returns:
            Batch analysis output
        """
        logger.info(f"Starting batch workflow for {len(mutations)} mutations")
        
        result = self.engine.analyze_batch(
            mutations,
            include_prioritization=prioritize,
            include_experiments=False
        )
        
        return self._format_output(result, output_format)
    
    def run_comparative_workflow(
        self,
        mutation_sets: Dict[str, List[str]],
        output_format: str = "json"
    ) -> Dict:
        """Compare multiple cohorts of mutations.
        
        Args:
            mutation_sets: Dict mapping cohort name to mutation lists
            output_format: Output format
        
        Returns:
            Comparative analysis output
        """
        logger.info(f"Starting comparative workflow for {len(mutation_sets)} cohorts")
        
        cohort_analyses = {}
        
        for cohort_name, mutations in mutation_sets.items():
            result = self.engine.analyze_batch(
                mutations,
                include_prioritization=True,
                include_experiments=False
            )
            cohort_analyses[cohort_name] = result
        
        # Generate comparison
        comparison = self._generate_comparison(cohort_analyses)
        
        output = {
            "workflow": "comparative",
            "cohorts": cohort_analyses,
            "comparison": comparison,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        return self._format_output(output, output_format)
    
    def _format_output(self, data: Dict, format_type: str) -> Dict:
        """Format output to desired format.
        
        Args:
            data: Data to format
            format_type: Output format
        
        Returns:
            Formatted output
        """
        if format_type == "json":
            return data
        elif format_type == "dict":
            return data
        else:
            logger.warning(f"Unknown output format: {format_type}")
            return data
    
    def _generate_comparison(self, cohort_analyses: Dict) -> Dict:
        """Generate comparative metrics across cohorts.
        
        Args:
            cohort_analyses: Dictionary of cohort analyses
        
        Returns:
            Comparison metrics
        """
        comparison = {
            "cohorts": {},
            "statistics": {},
        }
        
        for cohort_name, analysis in cohort_analyses.items():
            valid_analyses = [a for a in analysis.get("analyses", []) if a.get("valid")]
            
            if valid_analyses:
                avg_pathogenicity = sum(
                    a["prediction"]["pathogenicity"] for a in valid_analyses
                ) / len(valid_analyses)
                
                avg_composite = sum(
                    a["prediction"]["composite_score"] for a in valid_analyses
                ) / len(valid_analyses)
                
                comparison["cohorts"][cohort_name] = {
                    "count": len(valid_analyses),
                    "avg_pathogenicity": avg_pathogenicity,
                    "avg_composite_score": avg_composite,
                }
        
        return comparison
