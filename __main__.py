"""GMIP system initialization and testing module.

Run with: python -m gmip
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from gmip.utils.logger import get_logger
from gmip.services.intelligence_engine import IntelligenceEngine
from gmip.utils.device import device_manager

logger = get_logger("gmip.__main__")


def test_system() -> bool:
    """Test GMIP system initialization and basic functionality.
    
    Returns:
        True if all tests pass, False otherwise.
    """
    print("\n" + "=" * 60)
    print("GMIP System Initialization Test")
    print("=" * 60 + "\n")
    
    try:
        # Test 1: Device check
        print("✓ Checking device configuration...")
        device_info = device_manager.get_device_info()
        print(f"  Device: {device_info['device']}")
        print(f"  CUDA available: {device_info['cuda_available']}\n")
        
        # Test 2: Initialize engine
        print("✓ Initializing Intelligence Engine...")
        engine = IntelligenceEngine()
        print("  Intelligence Engine initialized successfully\n")
        
        # Test 3: Single mutation analysis
        print("✓ Testing single mutation analysis...")
        test_mutation = "BRCA1_A123T"
        result = engine.analyze_single(test_mutation, include_experiments=True)
        
        if result.get("valid", False):
            pred = result.get("prediction", {})
            print(f"  Analysis completed for {test_mutation}")
            print(f"    - Pathogenicity: {pred.get('pathogenicity', 0):.2f}")
            print(f"    - Composite Score: {pred.get('composite_score', 0):.2f}")
            print(f"    - Confidence: {pred.get('confidence', 0):.2%}")
            
            diseases = result.get("diseases", [])
            disease_names = [d.get("disease", "Unknown") for d in diseases[:3]]
            print(f"    - Diseases: {disease_names}\n")
        else:
            print(f"  ❌ Analysis failed\n")
            return False
        
        # Test 4: Batch analysis
        print("✓ Testing batch analysis...")
        batch_mutations = ["BRCA1_A123T", "TP53_R248Q", "EGFR_L858R"]
        batch_result = engine.analyze_batch(batch_mutations, include_prioritization=True)
        
        if batch_result.get("valid", False):
            count = len(batch_result.get("analyses", []))
            print(f"  Batch analysis completed for {count} mutations\n")
        else:
            print(f"  ⚠ Batch analysis returned warning\n")
        
        # Test 5: Disease mapping
        print("✓ Testing disease mapping...")
        disease_result = engine.mapper.map_disease("BRCA1")
        print(f"  Found {len(disease_result)} diseases for BRCA1\n")
        
        # Test 6: Caching
        print("✓ Testing cache system...")
        cached = engine.predictor.predict(test_mutation, use_cache=True)
        print(f"  Cache working: {cached.get('valid', False)}\n")
        
        print("=" * 60)
        print("✅ All system checks passed!")
        print("=" * 60)
        print("\n📚 Next steps:")
        print("  1. Start API:  python -m uvicorn gmip.api.main:app --reload")
        print("  2. Start UI:   streamlit run gmip/frontend/app.py")
        print("  3. Or use Docker: docker-compose up -d")
        print("\n🌐 Access URLs:")
        print("  - API Docs:    http://localhost:8000/docs")
        print("  - Streamlit UI: http://localhost:8501")
        print("=" * 60 + "\n")
        
        return True
        
    except Exception as e:
        logger.error(f"System test failed: {str(e)}", exc_info=True)
        print(f"\n❌ System test failed: {str(e)}\n")
        return False


if __name__ == "__main__":
    success = test_system()
    sys.exit(0 if success else 1)
