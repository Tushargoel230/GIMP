"""Gene-disease association mapping."""

from typing import Dict, List

from ..utils.logger import get_logger

logger = get_logger("gmip.data.gene_database")


class GeneDiseaseDB:
    """Gene to disease mapping database."""
    
    # Mock gene-disease associations
    ASSOCIATIONS = {
        "BRCA1": [
            {"disease": "Breast Cancer", "confidence": 0.95, "pubmed_count": 5000},
            {"disease": "Ovarian Cancer", "confidence": 0.93, "pubmed_count": 2500},
            {"disease": "Pancreatic Cancer", "confidence": 0.75, "pubmed_count": 300},
        ],
        "BRCA2": [
            {"disease": "Breast Cancer", "confidence": 0.94, "pubmed_count": 4500},
            {"disease": "Ovarian Cancer", "confidence": 0.92, "pubmed_count": 2000},
            {"disease": "Melanoma", "confidence": 0.70, "pubmed_count": 150},
            {"disease": "Prostate Cancer", "confidence": 0.80, "pubmed_count": 800},
        ],
        "TP53": [
            {"disease": "Li-Fraumeni Syndrome", "confidence": 0.98, "pubmed_count": 1200},
            {"disease": "Colorectal Cancer", "confidence": 0.85, "pubmed_count": 2000},
            {"disease": "Lung Cancer", "confidence": 0.75, "pubmed_count": 1500},
            {"disease": "Breast Cancer", "confidence": 0.80, "pubmed_count": 2200},
        ],
        "EGFR": [
            {"disease": "Lung Cancer", "confidence": 0.92, "pubmed_count": 3000},
            {"disease": "Glioblastoma", "confidence": 0.70, "pubmed_count": 400},
        ],
        "KRAS": [
            {"disease": "Pancreatic Cancer", "confidence": 0.91, "pubmed_count": 2200},
            {"disease": "Lung Cancer", "confidence": 0.88, "pubmed_count": 1800},
            {"disease": "Colorectal Cancer", "confidence": 0.85, "pubmed_count": 1400},
        ],
        "PTEN": [
            {"disease": "Cowden Syndrome", "confidence": 0.96, "pubmed_count": 600},
            {"disease": "Prostate Cancer", "confidence": 0.80, "pubmed_count": 1000},
            {"disease": "Breast Cancer", "confidence": 0.75, "pubmed_count": 900},
        ],
        "MYC": [
            {"disease": "Burkitt Lymphoma", "confidence": 0.94, "pubmed_count": 1500},
            {"disease": "Multiple Myeloma", "confidence": 0.82, "pubmed_count": 800},
        ],
        "APC": [
            {"disease": "Familial Adenomatous Polyposis", "confidence": 0.97, "pubmed_count": 2000},
            {"disease": "Colorectal Cancer", "confidence": 0.93, "pubmed_count": 3000},
        ],
        "STK11": [
            {"disease": "Peutz-Jeghers Syndrome", "confidence": 0.95, "pubmed_count": 400},
            {"disease": "Lung Cancer", "confidence": 0.72, "pubmed_count": 250},
        ],
    }
    
    @classmethod
    def get_diseases(cls, gene: str) -> List[Dict]:
        """Get associated diseases for a gene.
        
        Args:
            gene: Gene name
        
        Returns:
            List of disease associations with confidence scores
        """
        associations = cls.ASSOCIATIONS.get(gene, [])
        logger.debug(
            f"Retrieved {len(associations)} diseases for {gene}",
            extra={"context": {"gene": gene, "count": len(associations)}}
        )
        return associations
    
    @classmethod
    def get_top_diseases(cls, gene: str, top_k: int = 3) -> List[Dict]:
        """Get top-K diseases by confidence.
        
        Args:
            gene: Gene name
            top_k: Number of top diseases
        
        Returns:
            Top K disease associations
        """
        diseases = cls.get_diseases(gene)
        sorted_diseases = sorted(
            diseases,
            key=lambda x: x["confidence"],
            reverse=True
        )
        return sorted_diseases[:top_k]
    
    @classmethod
    def get_all_genes(cls) -> List[str]:
        """Get all genes in database."""
        return list(cls.ASSOCIATIONS.keys())
