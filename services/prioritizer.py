"""Mutation prioritization service using multi-factor scoring."""

from typing import Dict, List, Optional

from ..utils.logger import get_logger
from ..models.multi_factor_scoring import MultiFactorScorer, RankingEngine
from .predictor import MutationPredictorService

logger = get_logger("gmip.services.prioritizer")


class MutationPrioritizer:
    """Service for ranking and prioritizing mutations."""
    
    def __init__(self, predictor_service: Optional[MutationPredictorService] = None) -> None:
        """Initialize prioritizer.
        
        Args:
            predictor_service: Optional predictor service instance
        """
        self.predictor = predictor_service or MutationPredictorService()
        self.scorer = MultiFactorScorer()
        self.ranker = RankingEngine()
        
        logger.info("Initialized MutationPrioritizer")
    
    def prioritize(
        self,
        mutations: List[str],
        top_k: int = 10,
        include_scores: bool = True
    ) -> Dict:
        """Rank mutations by prioritization score.
        
        Args:
            mutations: List of mutation strings
            top_k: Number of top mutations to return
            include_scores: Whether to include detailed scores
        
        Returns:
            Prioritized mutations dictionary
        """
        logger.info(
            f"Prioritizing {len(mutations)} mutations",
            extra={"context": {"count": len(mutations)}}
        )
        
        # Predict all mutations
        predictions = self.predictor.predict_batch(mutations)
        
        # Filter valid predictions
        valid_predictions = [p for p in predictions["predictions"] if p["valid"]]
        
        if not valid_predictions:
            logger.warning("No valid predictions for prioritization")
            return {
                "ranked_mutations": [],
                "summary": {
                    "total_input": len(mutations),
                    "valid_predictions": 0,
                    "top_k": top_k,
                }
            }
        
        # Create mutation dicts for scoring
        mutation_dicts = [
            {"gene": p["gene"], "mutation": p["mutation"]}
            for p in valid_predictions
        ]
        pathogenicity_scores = [p["pathogenicity"] for p in valid_predictions]
        
        # Score mutations
        scored_mutations = self.scorer.batch_score(mutation_dicts, pathogenicity_scores)
        
        # Rank
        ranked = self.ranker.rank(scored_mutations)
        
        # Prepare output
        top_mutations = ranked[:top_k]
        
        output_mutations = []
        for mutation in top_mutations:
            output = {
                "rank": mutation["rank"],
                "mutation": mutation["mutation"]["mutation"],
                "gene": mutation["mutation"]["gene"],
                "composite_score": mutation["composite_score"],
                "confidence": next(
                    (p["confidence"] for p in valid_predictions if p["mutation"] == mutation["mutation"]["mutation"]),
                    0.5
                ),
            }
            
            if include_scores:
                output["factors"] = mutation["factors"]
                output["contributions"] = mutation["component_contributions"]
            
            output_mutations.append(output)
        
        logger.info(
            f"Prioritized mutations",
            extra={"context": {"top_k": len(top_mutations)}}
        )
        
        return {
            "ranked_mutations": output_mutations,
            "summary": {
                "total_input": len(mutations),
                "valid_predictions": len(valid_predictions),
                "ranked": len(top_mutations),
                "top_k": top_k,
            }
        }
    
    def get_prioritization_config(self) -> Dict:
        """Get prioritization scoring configuration."""
        return {
            "weights": self.scorer.weights,
            "description": "Multi-factor composite scoring for mutation prioritization",
        }
