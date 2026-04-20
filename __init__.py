"""GMIP main entry point for local testing."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.logger import gmip_logger
from utils.config import config
from services.intelligence_engine import IntelligenceEngine

logger = gmip_logger


def main():
    """Quick test of GMIP system."""
    logger.info("=" * 60)
    logger.info("GMIP System Initialization Test")
    logger.info("=" * 60)
    
    # Initialize engine
    logger.info("Initializing Intelligence Engine...")
    engine = IntelligenceEngine()
    
    # Test single mutation
    logger.info("\nTesting single mutation analysis...")
    test_mutation = "BRCA1_A123T"
    
    result = engine.analyze_single(test_mutation, include_experiments=True)
    
    if result["valid"]:
        logger.info(f"\n✅ Analysis completed for {test_mutation}")
        logger.info(f"  - Pathogenicity: {result['prediction']['pathogenicity']:.2f}")
        logger.info(f"  - Composite Score: {result['prediction']['composite_score']:.2f}")
        logger.info(f"  - Confidence: {result['prediction']['confidence']:.1%}")
        logger.info(f"  - Diseases: {[d['disease'] for d in result['diseases'][:3]]}")
    else:
        logger.error(f"❌ Analysis failed: {result.get('error')}")
    
    logger.info("\n" + "=" * 60)
    logger.info("System check complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
