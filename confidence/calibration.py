"""Confidence calibration system."""

from typing import Dict, List, Tuple
import numpy as np

from ..utils.logger import get_logger

logger = get_logger("gmip.confidence.calibration")


class ConfidenceCalibrator:
    """Calibrate model confidence scores."""
    
    def __init__(self) -> None:
        """Initialize calibrator."""
        self.calibration_data: List[Tuple[float, bool]] = []
        logger.info("Initialized ConfidenceCalibrator")
    
    def add_observation(self, confidence: float, is_correct: bool) -> None:
        """Add calibration observation.
        
        Args:
            confidence: Predicted confidence
            is_correct: Whether prediction was correct
        """
        self.calibration_data.append((confidence, is_correct))
    
    def get_calibrated_confidence(
        self,
        predicted_confidence: float,
        predicted_score: float
    ) -> Dict[str, float]:
        """Get calibrated confidence with uncertainty bounds.
        
        Args:
            predicted_confidence: Original confidence
            predicted_score: Prediction score
        
        Returns:
            Calibrated confidence with bounds
        """
        # Calculate uncertainty as 95% confidence interval
        uncertainty = 0.05 * (1 - predicted_confidence)  # Higher for low confidence
        
        lower_bound = max(0, predicted_score - 1.96 * uncertainty)
        upper_bound = min(1, predicted_score + 1.96 * uncertainty)
        
        return {
            "point_estimate": predicted_confidence,
            "lower_ci_95": lower_bound,
            "upper_ci_95": upper_bound,
            "uncertainty": uncertainty,
            "calibration_status": self._assess_calibration(predicted_confidence),
        }
    
    def _assess_calibration(self, confidence: float) -> str:
        """Assess calibration quality.
        
        Args:
            confidence: Confidence level
        
        Returns:
            Calibration status
        """
        if not self.calibration_data:
            return "uncalibrated"
        
        # Simple calibration check
        confidences = np.array([c for c, _ in self.calibration_data])
        correctness = np.array([int(c) for _, c in self.calibration_data])
        
        # Find empirical accuracy at this confidence level
        mask = confidences >= confidence
        if mask.sum() > 0:
            empirical_accuracy = correctness[mask].mean()
            if abs(empirical_accuracy - confidence) < 0.1:
                return "well_calibrated"
            else:
                return "needs_calibration"
        
        return "insufficient_data"
