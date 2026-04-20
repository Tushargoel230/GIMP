"""Mutation pathogenicity prediction service."""

import hashlib
from typing import Dict, List, Optional

from ..utils.logger import get_logger
from ..utils.cache import memory_cache, CacheDecorator
from ..data.preprocessing import DataPreprocessor
from ..models.mutation_model import create_model, MutationPredictor
from ..models.model_utils import ModelPredictor, UncertaintyEstimator
from ..models.multi_factor_scoring import MultiFactorScorer

logger = get_logger("gmip.services.predictor")


class MutationPredictorService:
    """Service for predicting mutation pathogenicity."""
    
    def __init__(self) -> None:
        """Initialize predictor service."""
        self.preprocessor = DataPreprocessor()
        self.model = create_model(vocab_size=self.preprocessor.tokenizer.get_vocab_size())
        self.predictor = ModelPredictor(self.model)
        self.uncertainty_estimator = UncertaintyEstimator(self.model)
        self.scorer = MultiFactorScorer()
        
        # Setup caching
        self._cache = memory_cache
        self._cache_decorator = CacheDecorator(self._cache, ttl=3600)  # 1 hour TTL
        
        logger.info("Initialized MutationPredictorService")
    
    def predict(
        self,
        mutation: str,
        use_cache: bool = True,
        compute_uncertainty: bool = False
    ) -> Dict:
        """Predict pathogenicity for a single mutation.
        
        Args:
            mutation: Mutation string (e.g., "BRCA1_A123T")
            use_cache: Whether to use cached results
            compute_uncertainty: Whether to estimate uncertainty
        
        Returns:
            Prediction dictionary
        """
        # Check cache
        cache_key = f"pred_{hashlib.md5(mutation.encode()).hexdigest()}"
        if use_cache:
            cached = self._cache.get(cache_key)
            if cached:
                logger.debug(f"Cache hit for {mutation}")
                return cached
        
        try:
            # Preprocess
            processed = self.preprocessor.process(mutation)
            if not processed["valid"]:
                logger.warning(f"Invalid mutation: {mutation}")
                return {
                    "mutation": mutation,
                    "valid": False,
                    "error": processed.get("error")
                }
            
            # Predict
            tokens = [processed["tokens"]]
            score = self.predictor.predict_single(processed["tokens"])
            
            # Estimate uncertainty if requested
            uncertainty = None
            if compute_uncertainty:
                means, stds = self.uncertainty_estimator.estimate_uncertainty(tokens)
                uncertainty = float(stds[0, 0])
            
            # Score with multi-factor
            scored = self.scorer.score(
                processed["gene"],
                score,
                {"mutation_type": processed["type"]}
            )
            
            result = {
                "mutation": mutation,
                "gene": processed["gene"],
                "pathogenicity": float(score),
                "composite_score": scored["composite_score"],
                "factors": scored["factors"],
                "uncertainty": uncertainty,
                "confidence": 1.0 - (uncertainty or 0.0),
                "valid": True,
            }
            
            # Cache result
            self._cache.set(cache_key, result, ttl=3600)
            
            logger.info(
                f"Predicted pathogenicity for {mutation}",
                extra={"context": {"mutation": mutation, "score": score}}
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Prediction failed for {mutation}: {e}")
            return {
                "mutation": mutation,
                "valid": False,
                "error": str(e)
            }
    
    def predict_batch(
        self,
        mutations: List[str],
        batch_size: int = 32,
        compute_uncertainty: bool = False
    ) -> Dict:
        """Predict pathogenicity for multiple mutations.
        
        Args:
            mutations: List of mutation strings
            batch_size: Batch size for processing
            compute_uncertainty: Whether to estimate uncertainty
        
        Returns:
            Dictionary with predictions and statistics
        """
        results = []
        valid_count = 0
        error_count = 0
        
        for mutation in mutations:
            result = self.predict(mutation, compute_uncertainty=compute_uncertainty)
            results.append(result)
            
            if result["valid"]:
                valid_count += 1
            else:
                error_count += 1
        
        return {
            "predictions": results,
            "summary": {
                "total": len(mutations),
                "valid": valid_count,
                "errors": error_count,
            }
        }
    
    def get_model_info(self) -> Dict:
        """Get model information."""
        return {
            "model_name": "MutationPredictor",
            "version": "2.0.0",
            "architecture": self.model.get_config(),
        }
