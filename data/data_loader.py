"""Data loading utilities for GMIP.

Loads gene information, disease associations,
and creates mock datasets for development.
"""

from typing import Dict, List, Tuple

from ..utils.logger import get_logger

logger = get_logger("gmip.data.data_loader")


class GeneDataLoader:
    """Load gene information and metadata."""
    
    # Mock gene database with expression levels
    GENE_EXPRESSION = {
        "BRCA1": 5.2,
        "BRCA2": 4.8,
        "TP53": 6.1,
        "EGFR": 7.2,
        "KRAS": 5.5,
        "MYC": 6.9,
        "PTEN": 4.3,
        "PIK3CA": 5.7,
        "APC": 4.5,
        "STK11": 3.8,
    }
    
    # Conservation scores (0.0-1.0)
    CONSERVATION_SCORES = {
        "BRCA1": 0.92,
        "BRCA2": 0.89,
        "TP53": 0.95,
        "EGFR": 0.87,
        "KRAS": 0.91,
        "MYC": 0.88,
        "PTEN": 0.90,
        "PIK3CA": 0.85,
        "APC": 0.89,
        "STK11": 0.86,
    }
    
    @classmethod
    def get_expression_level(cls, gene: str) -> float:
        """Get gene expression level.
        
        Args:
            gene: Gene name
        
        Returns:
            Expression level (0.0-10.0)
        """
        return cls.GENE_EXPRESSION.get(gene, 5.0)
    
    @classmethod
    def get_conservation_score(cls, gene: str) -> float:
        """Get gene conservation score.
        
        Args:
            gene: Gene name
        
        Returns:
            Conservation score (0.0-1.0)
        """
        return cls.CONSERVATION_SCORES.get(gene, 0.85)
    
    @classmethod
    def get_all_genes(cls) -> List[str]:
        """Get list of all genes in database."""
        return list(cls.GENE_EXPRESSION.keys())


class VariantDataLoader:
    """Load variant information and annotations."""
    
    # Mock ClinVar-like database
    CLINICAL_VARIANTS = {
        "BRCA1_A123T": {
            "clinical_significance": "pathogenic",
            "review_status": "multiple_submitters_no_conflict",
            "frequency": 0.0005,
        },
        "TP53_R248Q": {
            "clinical_significance": "pathogenic",
            "review_status": "multiple_submitters_no_conflict",
            "frequency": 0.0012,
        },
        "EGFR_L858R": {
            "clinical_significance": "likely_pathogenic",
            "review_status": "single_submitter",
            "frequency": 0.0008,
        },
        "KRAS_G12V": {
            "clinical_significance": "pathogenic",
            "review_status": "multiple_submitters_no_conflict",
            "frequency": 0.0025,
        },
    }
    
    @classmethod
    def get_variant_info(cls, mutation: str) -> Dict:
        """Get variant clinical information.
        
        Args:
            mutation: Mutation identifier
        
        Returns:
            Variant information or empty dict if not found
        """
        return cls.CLINICAL_VARIANTS.get(mutation, {})
    
    @classmethod
    def is_known_pathogenic(cls, mutation: str) -> bool:
        """Check if variant is known pathogenic.
        
        Args:
            mutation: Mutation identifier
        
        Returns:
            True if known pathogenic
        """
        info = cls.get_variant_info(mutation)
        return info.get("clinical_significance") in ["pathogenic", "likely_pathogenic"]


def create_mock_dataset(n_samples: int = 100) -> List[Dict]:
    """Create mock mutation dataset for development.
    
    Args:
        n_samples: Number of samples to generate
    
    Returns:
        List of mutation records
    """
    import random
    
    genes = GeneDataLoader.get_all_genes()
    aas = "ACDEFGHIKLMNPQRSTVWY"
    
    dataset = []
    for i in range(n_samples):
        gene = random.choice(genes)
        wt_aa = random.choice(aas)
        position = random.randint(1, 1000)
        mut_aa = random.choice(aas)
        
        mutation = f"{gene}_{wt_aa}{position}{mut_aa}"
        
        dataset.append({
            "mutation": mutation,
            "gene": gene,
            "position": position,
            "wt_aa": wt_aa,
            "mut_aa": mut_aa,
        })
    
    logger.info(f"Created mock dataset with {n_samples} samples")
    return dataset
