"""Explainability service for generating human-readable explanations."""

from typing import Dict, List

from ..utils.logger import get_logger
from ..data.data_loader import GeneDataLoader

logger = get_logger("gmip.services.explainer")


class ExplainabilityEngine:
    """Service for generating explanations of predictions."""
    
    def __init__(self) -> None:
        """Initialize explainability engine."""
        logger.info("Initialized ExplainabilityEngine")
    
    def explain(self, mutation: str, gene: str, prediction: Dict) -> Dict:
        """Generate explanation for a prediction.
        
        Args:
            mutation: Mutation string
            gene: Gene name
            prediction: Prediction dictionary
        
        Returns:
            Explanation dictionary
        """
        if not prediction.get("valid", False):
            return {
                "mutation": mutation,
                "explanation": "Unable to generate explanation for invalid prediction",
            }
        
        pathogenicity = prediction.get("pathogenicity", 0.0)
        
        # Generate explanation based on pathogenicity
        title = self._generate_title(pathogenicity)
        summary = self._generate_summary(mutation, gene, pathogenicity)
        factors = self._explain_factors(prediction.get("factors", {}))
        mechanisms = self._explain_mechanisms(gene, pathogenicity)
        
        logger.info(
            f"Generated explanation for {mutation}",
            extra={"context": {"mutation": mutation}}
        )
        
        return {
            "mutation": mutation,
            "gene": gene,
            "prediction_summary": title,
            "explanation": summary,
            "factor_contributions": factors,
            "biological_mechanisms": mechanisms,
            "confidence_level": self._get_confidence_text(prediction.get("confidence", 0.5)),
        }
    
    def _generate_title(self, pathogenicity: float) -> str:
        """Generate title based on pathogenicity."""
        if pathogenicity > 0.85:
            return "Likely Pathogenic"
        elif pathogenicity > 0.70:
            return "Probably Pathogenic"
        elif pathogenicity > 0.50:
            return "Uncertain"
        elif pathogenicity > 0.30:
            return "Probably Benign"
        else:
            return "Likely Benign"
    
    def _generate_summary(self, mutation: str, gene: str, pathogenicity: float) -> str:
        """Generate detailed summary."""
        if pathogenicity > 0.75:
            return (
                f"The {mutation} change in {gene} is predicted to be pathogenic. "
                f"This mutation is likely to disrupt protein structure or function, "
                f"resulting in significant biological consequences."
            )
        elif pathogenicity > 0.50:
            return (
                f"The {mutation} mutation in {gene} has uncertain pathogenicity. "
                f"It may affect protein function to some degree but requires further investigation."
            )
        else:
            return (
                f"The {mutation} alteration in {gene} is predicted to be benign and unlikely "
                f"to cause significant functional consequences."
            )
    
    def _explain_factors(self, factors: Dict) -> Dict:
        """Explain factor contributions."""
        explanations = {}
        
        if "pathogenicity" in factors:
            path = factors["pathogenicity"]
            explanations["pathogenicity"] = (
                f"Direct prediction score: {path:.2f} "
                f"(indicates {'strong' if path > 0.7 else 'moderate' if path > 0.4 else 'weak'} sequence alteration)"
            )
        
        if "expression" in factors:
            expr = factors["expression"]
            explanations["expression"] = (
                f"Gene expression level: {expr:.2f} "
                f"(highly expressed genes may have greater impact if mutated)"
            )
        
        if "conservation" in factors:
            cons = factors["conservation"]
            explanations["conservation"] = (
                f"Conservation score: {cons:.2f} "
                f"(conserved positions across species are more likely functionally important)"
            )
        
        if "pathway" in factors:
            path = factors["pathway"]
            explanations["pathway"] = (
                f"Pathway involvement: {path:.2f} "
                f"(mutations in disease-associated pathways have higher impact)"
            )
        
        if "clinical" in factors:
            clin = factors["clinical"]
            explanations["clinical"] = (
                f"Clinical significance: {clin:.2f} "
                f"(genes with multiple disease associations suggest higher importance)"
            )
        
        return explanations
    
    def _explain_mechanisms(self, gene: str, pathogenicity: float) -> List[str]:
        """Explain potential biological mechanisms."""
        mechanisms = []
        
        # Get gene info
        expression = GeneDataLoader.get_expression_level(gene)
        
        if pathogenicity > 0.75:
            mechanisms.append(
                f"May disrupt protein-protein interactions in {gene}"
            )
            mechanisms.append(
                f"Likely affects protein stability or localization"
            )
            mechanisms.append(
                f"Could impair catalytic activity if {gene} is an enzyme"
            )
            
            if expression > 6.0:
                mechanisms.append(
                    f"{gene} is highly expressed; loss of function could significantly impact cell biology"
                )
        
        elif pathogenicity > 0.50:
            mechanisms.append(
                f"May alter {gene} function partially"
            )
            mechanisms.append(
                f"Could affect regulatory interactions"
            )
        
        return mechanisms
    
    def _get_confidence_text(self, confidence: float) -> str:
        """Convert confidence to text."""
        if confidence > 0.9:
            return "Very High"
        elif confidence > 0.75:
            return "High"
        elif confidence > 0.60:
            return "Moderate"
        elif confidence > 0.40:
            return "Low"
        else:
            return "Very Low"
    
    def batch_explain(self, analyses: List[Dict]) -> List[Dict]:
        """Explain multiple analyses.
        
        Args:
            analyses: List of analysis dicts
        
        Returns:
            List of explanations
        """
        explanations = []
        
        for analysis in analyses:
            exp = self.explain(
                analysis["mutation"],
                analysis["gene"],
                analysis
            )
            explanations.append(exp)
        
        return explanations
