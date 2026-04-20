"""Data preprocessing utilities for GMIP.

Handles mutation string parsing, validation, and
transformation into model-ready formats.
"""

import re
from typing import Dict, List, Optional, Tuple

from ..utils.logger import get_logger

logger = get_logger("gmip.data.preprocessing")


class MutationParser:
    """Parse and validate mutation strings."""
    
    # Supported mutation formats:
    # - GENE_WT_POS_MUT: BRCA1_A123T (protein mutation)
    # - GENE_C_POS_MUT: BRCA1_c.369C>T (DNA mutation)
    # - GENE_HGVSp: BRCA1_p.Ala123Thr (HGVS protein)
    
    MUTATION_PATTERN = re.compile(
        r"^(?P<gene>[A-Z0-9]+)_(?P<mut>.+)$"
    )
    
    AA_CODES_3TO1 = {
        'Ala': 'A', 'Arg': 'R', 'Asn': 'N', 'Asp': 'D', 'Cys': 'C',
        'Gln': 'Q', 'Glu': 'E', 'Gly': 'G', 'His': 'H', 'Ile': 'I',
        'Leu': 'L', 'Lys': 'K', 'Met': 'M', 'Phe': 'F', 'Pro': 'P',
        'Ser': 'S', 'Thr': 'T', 'Trp': 'W', 'Tyr': 'Y', 'Val': 'V',
    }
    
    @classmethod
    def parse(cls, mutation_string: str) -> Dict[str, str]:
        """Parse mutation string.
        
        Args:
            mutation_string: e.g., "BRCA1_A123T"
        
        Returns:
            Dictionary with parsed components
            
        Raises:
            ValueError: If mutation format is invalid
        """
        match = cls.MUTATION_PATTERN.match(mutation_string.strip())
        if not match:
            raise ValueError(f"Invalid mutation format: {mutation_string}")
        
        gene = match.group("gene")
        mutation = match.group("mut")
        
        parsed = {
            "gene": gene,
            "mutation": mutation,
            "mutation_type": cls._infer_type(mutation),
            "is_frameshift": cls._is_frameshift(mutation),
            "is_nonsense": cls._is_nonsense(mutation),
            "is_synonymous": cls._is_synonymous(mutation),
        }
        
        logger.debug(
            f"Parsed mutation: {mutation_string}",
            extra={"context": parsed}
        )
        
        return parsed
    
    @staticmethod
    def _infer_type(mutation: str) -> str:
        """Infer mutation type."""
        if re.match(r"^c\.\d+[+-]\d+", mutation):
            return "intronic"
        elif re.match(r"^c\.-", mutation):
            return "promoter"
        elif re.match(r"^[A-Z]\d+[A-Z]$", mutation):
            return "missense"
        elif re.match(r"^[A-Z]\d+\*$", mutation):
            return "nonsense"
        elif "del" in mutation.lower():
            return "deletion"
        elif "ins" in mutation.lower():
            return "insertion"
        elif "dup" in mutation.lower():
            return "duplication"
        else:
            return "other"
    
    @staticmethod
    def _is_frameshift(mutation: str) -> bool:
        """Check if mutation is frameshift."""
        return any(term in mutation.lower() for term in ["del", "ins", "dup"])
    
    @staticmethod
    def _is_nonsense(mutation: str) -> bool:
        """Check if mutation is nonsense."""
        return bool(re.search(r"\d+\*", mutation))
    
    @staticmethod
    def _is_synonymous(mutation: str) -> bool:
        """Check if mutation is synonymous (same AA)."""
        match = re.match(r"^([A-Z])(\d+)\1$", mutation)
        return bool(match)


class MutationTokenizer:
    """Tokenize mutation strings for embedding."""
    
    VOCAB = {
        # Genes (sample)
        "BRCA1": 1, "BRCA2": 2, "TP53": 3, "EGFR": 4, "KRAS": 5,
        "MYC": 6, "PTEN": 7, "PIK3CA": 8, "APC": 9, "STK11": 10,
        
        # Amino acids
        "A": 11, "R": 12, "N": 13, "D": 14, "C": 15,
        "Q": 16, "E": 17, "G": 18, "H": 19, "I": 20,
        "L": 21, "K": 22, "M": 23, "F": 24, "P": 25,
        "S": 26, "T": 27, "W": 28, "Y": 29, "V": 30,
        
        # Mutation types
        "missense": 31, "nonsense": 32, "insertion": 33,
        "deletion": 34, "duplication": 35, "frameshift": 36,
        "intronic": 37, "promoter": 38, "other": 39,
        
        # Special tokens
        "<PAD>": 0, "<UNK>": 40,
    }
    
    def tokenize(self, mutation_string: str) -> List[int]:
        """Tokenize mutation string.
        
        Args:
            mutation_string: e.g., "BRCA1_A123T"
        
        Returns:
            List of token IDs
        """
        tokens = []
        
        try:
            parsed = MutationParser.parse(mutation_string)
        except ValueError:
            logger.warning(f"Failed to parse mutation: {mutation_string}")
            return [self.VOCAB.get("<UNK>", 40)]
        
        # Gene token
        gene = parsed["gene"]
        tokens.append(self.VOCAB.get(gene, self.VOCAB["<UNK>"]))
        
        # Mutation type token
        mut_type = parsed["mutation_type"]
        tokens.append(self.VOCAB.get(mut_type, self.VOCAB["<UNK>"]))
        
        # Extract position and AAs from mutation string
        match = re.match(r"^([A-Z])(\d+)([A-Z\*])$", parsed["mutation"])
        if match:
            wt_aa = match.group(1)
            mut_aa = match.group(3)
            
            tokens.append(self.VOCAB.get(wt_aa, self.VOCAB["<UNK>"]))
            tokens.append(self.VOCAB.get(mut_aa, self.VOCAB["<UNK>"]))
        
        return tokens
    
    def get_vocab_size(self) -> int:
        """Get vocabulary size."""
        return len(self.VOCAB)


class DataPreprocessor:
    """Main preprocessing pipeline."""
    
    def __init__(self) -> None:
        """Initialize preprocessor."""
        self.parser = MutationParser()
        self.tokenizer = MutationTokenizer()
    
    def process(self, mutation_string: str) -> Dict:
        """Process mutation string end-to-end.
        
        Args:
            mutation_string: Raw mutation string
        
        Returns:
            Processed mutation data
        """
        try:
            parsed = self.parser.parse(mutation_string)
            tokens = self.tokenizer.tokenize(mutation_string)
            
            return {
                "original": mutation_string,
                "gene": parsed["gene"],
                "mutation": parsed["mutation"],
                "type": parsed["mutation_type"],
                "tokens": tokens,
                "is_frameshift": parsed["is_frameshift"],
                "is_nonsense": parsed["is_nonsense"],
                "is_synonymous": parsed["is_synonymous"],
                "valid": True,
            }
        except Exception as e:
            logger.warning(f"Failed to process mutation {mutation_string}: {e}")
            return {
                "original": mutation_string,
                "valid": False,
                "error": str(e),
            }
