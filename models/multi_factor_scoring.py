"""Multi-factor scoring system for pharma-grade mutation prioritization.

Combines pathogenicity, gene expression, pathway involvement,
conservation, and clinical significance into composite scores.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from ..utils.config import config
from ..utils.logger import get_logger
from ..data.data_loader import GeneDataLoader
from ..data.gene_database import GeneDiseaseDB

logger = get_logger("gmip.models.multi_factor_scoring")


@dataclass
class ScoringFactors:
    """Individual scoring factors."""
    pathogenicity: float  # 0.0-1.0
    expression: float    # 0.0-10.0, normalized to 0-1
    pathway: float       # 0.0-1.0
    conservation: float  # 0.0-1.0
    clinical: float      # 0.0-1.0


class MultiFactorScorer:
    """Composite mutation prioritization scoring system."""
    
    def __init__(self) -> None:
        """Initialize scorer."""
        self.weights = {
            "pathogenicity": config.scoring.weight_pathogenicity,
            "expression": config.scoring.weight_expression,
            "pathway": config.scoring.weight_pathway,
            "conservation": config.scoring.weight_conservation,
            "clinical": config.scoring.weight_clinical,
        }
        
        logger.info(
            "Initialized MultiFactorScorer",
            extra={"context": {"weights": self.weights}}
        )
    
    def score(
        self,
        gene: str,
        pathogenicity: float,
        additional_context: Optional[Dict] = None
    ) -> Dict:
        """Calculate composite mutation score.
        
        Args:
            gene: Gene name
            pathogenicity: Pathogenicity score (0.0-1.0)
            additional_context: Optional additional data
        
        Returns:
            Scoring dictionary with breakdown
        """
        additional_context = additional_context or {}
        
        # Get factors
        expression_score = self._score_expression(gene)
        pathway_score = self._score_pathway(gene, additional_context)
        conservation_score = GeneDataLoader.get_conservation_score(gene)
        clinical_score = self._score_clinical(gene, additional_context)
        
        factors = ScoringFactors(
            pathogenicity=pathogenicity,
            expression=expression_score,
            pathway=pathway_score,
            conservation=conservation_score,
            clinical=clinical_score,
        )
        
        # Calculate composite score
        composite = (
            self.weights["pathogenicity"] * factors.pathogenicity +
            self.weights["expression"] * factors.expression +
            self.weights["pathway"] * factors.pathway +
            self.weights["conservation"] * factors.conservation +
            self.weights["clinical"] * factors.clinical
        )
        
        return {
            "composite_score": composite,
            "factors": {
                "pathogenicity": factors.pathogenicity,
                "expression": factors.expression,
                "pathway": factors.pathway,
                "conservation": factors.conservation,
                "clinical": factors.clinical,
            },
            "component_contributions": {
                "pathogenicity_contribution": self.weights["pathogenicity"] * factors.pathogenicity,
                "expression_contribution": self.weights["expression"] * factors.expression,
                "pathway_contribution": self.weights["pathway"] * factors.pathway,
                "conservation_contribution": self.weights["conservation"] * factors.conservation,
                "clinical_contribution": self.weights["clinical"] * factors.clinical,
            },
        }
    
    def _score_expression(self, gene: str) -> float:
        """Score gene expression level (high expression = higher score).
        
        Args:
            gene: Gene name
        
        Returns:
            Expression score (0.0-1.0)
        """
        expression = GeneDataLoader.get_expression_level(gene)
        # Normalize to 0-1 (assuming max expression ~10)
        normalized = min(expression / 10.0, 1.0)
        return normalized
    
    def _score_pathway(self, gene: str, context: Dict) -> float:
        """Score gene pathway involvement.
        
        Args:
            gene: Gene name
            context: Additional context
        
        Returns:
            Pathway score (0.0-1.0)
        """
        # Mock pathway scoring: higher for tumor suppressors and oncogenes
        tumor_suppressors = {"TP53", "BRCA1", "BRCA2", "APC", "PTEN", "STK11"}
        oncogenes = {"KRAS", "MYC", "EGFR", "PIK3CA"}
        
        if gene in tumor_suppressors or gene in oncogenes:
            return 0.85
        else:
            return 0.50
    
    def _score_clinical(self, gene: str, context: Dict) -> float:
        """Score clinical significance.
        
        Args:
            gene: Gene name
            context: Additional context
        
        Returns:
            Clinical score (0.0-1.0)
        """
        # Number of associated diseases indicates clinical significance
        diseases = GeneDiseaseDB.get_diseases(gene)
        
        if len(diseases) >= 3:
            return 0.9
        elif len(diseases) >= 2:
            return 0.7
        elif len(diseases) >= 1:
            return 0.5
        else:
            return 0.2
    
    def batch_score(
        self,
        mutations: List[Dict],
        pathogenicity_scores: List[float]
    ) -> List[Dict]:
        """Score multiple mutations.
        
        Args:
            mutations: List of mutation dicts with 'gene' key
            pathogenicity_scores: List of pathogenicity scores
        
        Returns:
            List of scored mutations
        """
        results = []
        for mutation, path_score in zip(mutations, pathogenicity_scores):
            scored = self.score(mutation["gene"], path_score)
            scored["mutation"] = mutation
            results.append(scored)
        
        return results


class RankingEngine:
    """Rank mutations based on composite scores."""
    
    @staticmethod
    def rank(
        scored_mutations: List[Dict],
        reverse: bool = True
    ) -> List[Dict]:
        """Rank mutations by composite score.
        
        Args:
            scored_mutations: List of scored mutations
            reverse: Sort descending (higher = better)
        
        Returns:
            Ranked list with rank field added
        """
        sorted_mutations = sorted(
            scored_mutations,
            key=lambda x: x["composite_score"],
            reverse=reverse
        )
        
        # Add rank
        for i, mutation in enumerate(sorted_mutations, 1):
            mutation["rank"] = i
        
        return sorted_mutations
