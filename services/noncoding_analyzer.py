"""Non-coding mutation analysis service."""

import re
from typing import Dict, List, Optional

from ..utils.logger import get_logger

logger = get_logger("gmip.services.noncoding_analyzer")


class NonCodingAnalyzer:
    """Service for analyzing non-coding mutations."""
    
    # Regulatory element patterns
    REGULATORY_PATTERNS = {
        "promoter": [r"^c\.-\d+", r"promoter"],
        "enhancer": [r"enhancer", r"enh"],
        "silencer": [r"silencer"],
        "tss": [r"TSS", r"transcription_start"],
        "utr_5": [r"5'UTR", r"5UTR", r"5.UTR"],
        "utr_3": [r"3'UTR", r"3UTR", r"3.UTR"],
        "intron": [r"^c\.\d+[+-]\d+", r"intron"],
        "splice_site": [r"splice", r"ss"],
    }
    
    # Mock transcription factor binding sites
    TF_BINDING_MOTIFS = {
        "TP53": {"name": "TP53", "conservation": 0.92},
        "CREB": {"name": "CREB", "conservation": 0.85},
        "NFkB": {"name": "NFkB", "conservation": 0.88},
        "SP1": {"name": "SP1", "conservation": 0.90},
    }
    
    def __init__(self) -> None:
        """Initialize non-coding analyzer."""
        logger.info("Initialized NonCodingAnalyzer")
    
    def analyze(self, mutation: str, gene: str) -> Dict:
        """Analyze non-coding mutation.
        
        Args:
            mutation: Mutation string
            gene: Gene name
        
        Returns:
            Analysis dictionary
        """
        # Detect regulatory type
        regulatory_type = self._detect_regulatory_type(mutation)
        
        # Find potential TF binding sites
        tf_sites = self._predict_tf_sites(mutation, gene)
        
        # Calculate conservation
        conservation = self._calculate_conservation(mutation, gene)
        
        # Calculate pathogenicity for non-coding
        noncoding_pathogenicity = self._score_noncoding(regulatory_type, tf_sites)
        
        logger.info(
            f"Analyzed non-coding mutation {mutation}",
            extra={"context": {"regulatory_type": regulatory_type}}
        )
        
        return {
            "mutation": mutation,
            "gene": gene,
            "is_noncoding": regulatory_type != "coding",
            "regulatory_type": regulatory_type,
            "tf_binding_sites": tf_sites,
            "conservation_score": conservation,
            "noncoding_pathogenicity": noncoding_pathogenicity,
            "impact_summary": self._generate_impact_summary(
                regulatory_type, noncoding_pathogenicity
            ),
        }
    
    def _detect_regulatory_type(self, mutation: str) -> str:
        """Detect regulatory element type from mutation string.
        
        Args:
            mutation: Mutation string
        
        Returns:
            Regulatory type
        """
        for element_type, patterns in self.REGULATORY_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, mutation, re.IGNORECASE):
                    return element_type
        
        return "coding"
    
    def _predict_tf_sites(self, mutation: str, gene: str) -> List[Dict]:
        """Predict TF binding sites affected by mutation.
        
        Args:
            mutation: Mutation string
            gene: Gene name
        
        Returns:
            List of affected TF sites
        """
        sites = []
        
        # Mock prediction: check if regulatory element type suggests TF binding
        regulatory_type = self._detect_regulatory_type(mutation)
        
        if regulatory_type in ["promoter", "enhancer"]:
            # Assign random subset of TFs
            import random
            n_tfs = random.randint(1, 3)
            selected_tfs = random.sample(list(self.TF_BINDING_MOTIFS.items()), min(n_tfs, len(self.TF_BINDING_MOTIFS)))
            
            for tf_name, tf_info in selected_tfs:
                sites.append({
                    "transcription_factor": tf_name,
                    "binding_affinity": round(random.uniform(0.70, 0.99), 2),
                    "conservation": tf_info["conservation"],
                    "effect": random.choice(["gained", "lost", "altered"]),
                })
        
        return sites
    
    def _calculate_conservation(self, mutation: str, gene: str) -> float:
        """Calculate conservation score for non-coding region.
        
        Args:
            mutation: Mutation string
            gene: Gene name
        
        Returns:
            Conservation score (0.0-1.0)
        """
        regulatory_type = self._detect_regulatory_type(mutation)
        
        # Mock conservation: promoters are typically highly conserved
        conservation_map = {
            "promoter": 0.92,
            "enhancer": 0.75,
            "silencer": 0.70,
            "utr_5": 0.85,
            "utr_3": 0.65,
            "intron": 0.60,
            "splice_site": 0.95,
            "coding": 1.0,
            "tss": 0.90,
        }
        
        return conservation_map.get(regulatory_type, 0.70)
    
    def _score_noncoding(self, regulatory_type: str, tf_sites: List[Dict]) -> float:
        """Score pathogenicity of non-coding mutation.
        
        Args:
            regulatory_type: Type of regulatory element
            tf_sites: TF binding sites affected
        
        Returns:
            Pathogenicity score (0.0-1.0)
        """
        # Base scores for regulatory types
        base_scores = {
            "splice_site": 0.90,
            "promoter": 0.75,
            "enhancer": 0.50,
            "utr_5": 0.35,
            "utr_3": 0.25,
            "intron": 0.15,
            "coding": 0.0,
        }
        
        base_score = base_scores.get(regulatory_type, 0.20)
        
        # Boost score if TF sites affected
        if tf_sites:
            # Average binding affinity
            avg_affinity = sum(s["binding_affinity"] for s in tf_sites) / len(tf_sites)
            tf_boost = avg_affinity * 0.2
            base_score = min(1.0, base_score + tf_boost)
        
        return base_score
    
    def _generate_impact_summary(self, regulatory_type: str, pathogenicity: float) -> str:
        """Generate text summary of impact.
        
        Args:
            regulatory_type: Type of regulatory element
            pathogenicity: Pathogenicity score
        
        Returns:
            Summary text
        """
        if pathogenicity > 0.7:
            severity = "high impact"
        elif pathogenicity > 0.4:
            severity = "moderate impact"
        else:
            severity = "low impact"
        
        return f"Non-coding mutation in {regulatory_type} region with {severity} on gene regulation"
    
    def batch_analyze(self, mutations: List[Dict]) -> Dict:
        """Analyze multiple non-coding mutations.
        
        Args:
            mutations: List of mutation dicts with 'mutation' and 'gene' keys
        
        Returns:
            Analysis results
        """
        results = []
        
        for mutation in mutations:
            analysis = self.analyze(
                mutation["mutation"],
                mutation["gene"]
            )
            results.append(analysis)
        
        return {
            "analyses": results,
            "count": len(results),
        }
