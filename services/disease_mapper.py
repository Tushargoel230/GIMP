"""Disease association mapping service."""

from typing import Dict, List

from ..utils.logger import get_logger
from ..data.gene_database import GeneDiseaseDB

logger = get_logger("gmip.services.disease_mapper")


class DiseaseMapper:
    """Service for mapping mutations to associated diseases."""
    
    def __init__(self) -> None:
        """Initialize disease mapper."""
        self.db = GeneDiseaseDB()
        logger.info("Initialized DiseaseMapper")
    
    def get_diseases(self, gene: str, top_k: int = 5) -> Dict:
        """Get diseases associated with a gene.
        
        Args:
            gene: Gene name
            top_k: Number of top diseases to return
        
        Returns:
            Disease associations dictionary
        """
        try:
            diseases = self.db.get_top_diseases(gene, top_k)
            
            logger.info(
                f"Retrieved {len(diseases)} diseases for {gene}",
                extra={"context": {"gene": gene, "count": len(diseases)}}
            )
            
            return {
                "gene": gene,
                "diseases": diseases,
                "count": len(diseases),
            }
        except Exception as e:
            logger.error(f"Failed to get diseases for {gene}: {e}")
            return {
                "gene": gene,
                "diseases": [],
                "count": 0,
                "error": str(e),
            }
    
    def get_disease_associations(self, mutations: List[Dict]) -> Dict:
        """Get disease associations for multiple mutations.
        
        Args:
            mutations: List of mutations with 'gene' key
        
        Returns:
            Disease associations for all mutations
        """
        associations = {}
        
        for mutation in mutations:
            gene = mutation.get("gene")
            if not gene:
                continue
            
            if gene not in associations:
                disease_info = self.get_diseases(gene)
                associations[gene] = disease_info["diseases"]
        
        logger.info(
            f"Retrieved disease associations for {len(associations)} genes",
            extra={"context": {"gene_count": len(associations)}}
        )
        
        return {
            "associations": associations,
            "gene_count": len(associations),
        }
    
    def find_genes_for_disease(self, disease: str) -> Dict:
        """Find genes associated with a disease.
        
        Args:
            disease: Disease name
        
        Returns:
            Gene associations
        """
        all_genes = self.db.get_all_genes()
        genes_for_disease = []
        
        for gene in all_genes:
            diseases = self.db.get_diseases(gene)
            matching = [d for d in diseases if disease.lower() in d["disease"].lower()]
            
            if matching:
                genes_for_disease.append({
                    "gene": gene,
                    "associations": matching,
                })
        
        logger.info(
            f"Found {len(genes_for_disease)} genes for disease {disease}",
            extra={"context": {"disease": disease, "count": len(genes_for_disease)}}
        )
        
        return {
            "disease": disease,
            "genes": genes_for_disease,
            "count": len(genes_for_disease),
        }
