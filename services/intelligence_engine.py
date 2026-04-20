"""Intelligence Engine - Central orchestration for GMIP services."""

import uuid
from typing import Dict, List, Optional
from datetime import datetime

from ..utils.logger import get_logger
from ..utils.cache import memory_cache
from ..metrics.metrics_engine import metrics_engine
from .predictor import MutationPredictorService
from .prioritizer import MutationPrioritizer
from .disease_mapper import DiseaseMapper
from .noncoding_analyzer import NonCodingAnalyzer
from .explainer import ExplainabilityEngine
from .experiment_simulator import ExperimentSimulator

logger = get_logger("gmip.services.intelligence_engine")


class IntelligenceEngine:
    """Central orchestration layer coordinating all GMIP services."""
    
    def __init__(self) -> None:
        """Initialize intelligence engine with all services."""
        self.predictor = MutationPredictorService()
        self.prioritizer = MutationPrioritizer(self.predictor)
        self.disease_mapper = DiseaseMapper()
        self.noncoding_analyzer = NonCodingAnalyzer()
        self.explainer = ExplainabilityEngine()
        self.experiment_simulator = ExperimentSimulator()
        
        logger.info("Initialized IntelligenceEngine with all services")
    
    def analyze_single(
        self,
        mutation: str,
        include_experiments: bool = True
    ) -> Dict:
        """Analyze single mutation with all services.
        
        Args:
            mutation: Mutation string
            include_experiments: Whether to simulate experiments
        
        Returns:
            Complete analysis result
        """
        query_id = str(uuid.uuid4())
        start_time = datetime.utcnow()
        
        logger.info(
            f"Starting single mutation analysis for {mutation}",
            extra={"context": {"query_id": query_id, "mutation": mutation}}
        )
        
        try:
            # Predict pathogenicity
            prediction = self.predictor.predict(mutation, compute_uncertainty=True)
            
            if not prediction["valid"]:
                return {
                    "query_id": query_id,
                    "mutation": mutation,
                    "valid": False,
                    "error": prediction.get("error"),
                }
            
            # Extract gene from prediction
            gene = prediction["gene"]
            
            # Analyze non-coding aspects
            noncoding = self.noncoding_analyzer.analyze(mutation, gene)
            
            # Map diseases
            diseases = self.disease_mapper.get_diseases(gene)
            
            # Generate explanation
            explanation = self.explainer.explain(mutation, gene, prediction)
            
            # Simulate experiments if requested
            experiments = None
            if include_experiments:
                experiments = self.experiment_simulator.simulate(mutation, gene, prediction)
            
            # Calculate duration
            duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            # Record metrics
            metrics_engine.record_query(
                query_id=query_id,
                service="intelligence_engine.analyze_single",
                duration_ms=duration_ms,
                model_version="2.0.0",
                input_hash="",
                output_hash="",
                confidence=prediction.get("confidence", 0.5),
            )
            
            result = {
                "query_id": query_id,
                "mutation": mutation,
                "gene": gene,
                "valid": True,
                "prediction": {
                    "pathogenicity": prediction["pathogenicity"],
                    "composite_score": prediction["composite_score"],
                    "confidence": prediction["confidence"],
                    "uncertainty": prediction.get("uncertainty"),
                },
                "noncoding": noncoding,
                "diseases": diseases["diseases"],
                "explanation": explanation,
                "experiments": experiments,
                "processing_time_ms": duration_ms,
            }
            
            logger.info(
                f"Completed analysis for {mutation}",
                extra={"context": {"query_id": query_id, "duration_ms": duration_ms}}
            )
            
            return result
            
        except Exception as e:
            logger.error(
                f"Analysis failed for {mutation}",
                extra={"context": {"query_id": query_id, "error": str(e)}}
            )
            return {
                "query_id": query_id,
                "mutation": mutation,
                "valid": False,
                "error": str(e),
            }
    
    def analyze_batch(
        self,
        mutations: List[str],
        include_prioritization: bool = True,
        include_experiments: bool = False
    ) -> Dict:
        """Analyze batch of mutations.
        
        Args:
            mutations: List of mutation strings
            include_prioritization: Whether to prioritize mutations
            include_experiments: Whether to simulate experiments
        
        Returns:
            Batch analysis result
        """
        query_id = str(uuid.uuid4())
        start_time = datetime.utcnow()
        
        logger.info(
            f"Starting batch analysis for {len(mutations)} mutations",
            extra={"context": {"query_id": query_id, "count": len(mutations)}}
        )
        
        # Analyze individual mutations
        analyses = []
        valid_mutations = []
        
        for mutation in mutations:
            analysis = self.analyze_single(mutation, include_experiments=include_experiments)
            analyses.append(analysis)
            
            if analysis["valid"]:
                valid_mutations.append(mutation)
        
        # Prioritize if requested
        prioritization = None
        if include_prioritization and valid_mutations:
            prioritization = self.prioritizer.prioritize(valid_mutations, top_k=min(10, len(valid_mutations)))
        
        duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        result = {
            "query_id": query_id,
            "analyses": analyses,
            "prioritization": prioritization,
            "summary": {
                "total_input": len(mutations),
                "valid": sum(1 for a in analyses if a["valid"]),
                "errors": sum(1 for a in analyses if not a["valid"]),
                "processing_time_ms": duration_ms,
            }
        }
        
        logger.info(
            f"Completed batch analysis",
            extra={"context": {"query_id": query_id, "duration_ms": duration_ms}}
        )
        
        return result
    
    def get_system_status(self) -> Dict:
        """Get system status and metrics."""
        metrics = metrics_engine.get_metrics_snapshot()
        
        return {
            "status": "operational",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "predictor": "ready",
                "prioritizer": "ready",
                "disease_mapper": "ready",
                "noncoding_analyzer": "ready",
                "explainer": "ready",
                "experiment_simulator": "ready",
            },
            "metrics": {
                "total_queries": metrics.total_queries,
                "avg_latency_ms": metrics.avg_latency_ms,
                "accuracy": metrics.model_accuracy,
                "concept_drift_detected": metrics.concept_drift_detected,
            }
        }
