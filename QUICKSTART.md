# Quick Start Guide

## Installation (5 minutes)

### On WSL2/Ubuntu

```bash
# Navigate to gmip directory
cd /home/tushar/gmip

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Test system
python -m gmip
```

Expected output:
```
============================================================
GMIP System Initialization Test
============================================================
Initializing Intelligence Engine...

Testing single mutation analysis...

✅ Analysis completed for BRCA1_A123T
  - Pathogenicity: 0.87
  - Composite Score: 0.82
  - Confidence: 0.91%
  - Diseases: ['Breast Cancer', 'Ovarian Cancer', 'Pancreatic Cancer']

============================================================
System check complete!
============================================================
```

## Running the System

### Option A: API Only (Fastest)
```bash
# Terminal window
python -m uvicorn gmip.api.main:app --reload

# Test with curl
curl -X POST "http://localhost:8000/full-analysis" \
  -H "Content-Type: application/json" \
  -d '{"mutation": "BRCA1_A123T"}'

# Swagger UI: http://localhost:8000/docs
```

### Option B: API + Streamlit UI (Recommended)
```bash
# Terminal 1: API
python -m uvicorn gmip.api.main:app --reload

# Terminal 2: UI
streamlit run gmip/frontend/app.py

# Access: http://localhost:8501
```

### Option C: Docker (No installation needed)
```bash
docker-compose up -d

# Access:
# - API: http://localhost:8000/docs
# - UI: http://localhost:8501

# View logs
docker-compose logs -f api

# Stop
docker-compose down
```

## First Analysis

### Via API (curl)
```bash
# Single mutation
curl -X POST "http://localhost:8000/full-analysis" \
  -H "Content-Type: application/json" \
  -d '{"mutation": "BRCA1_A123T"}'

# Batch analysis
curl -X POST "http://localhost:8000/research-analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "mutations": ["BRCA1_A123T", "TP53_R248Q"],
    "include_prioritization": true
  }'
```

### Via Streamlit UI
1. Open http://localhost:8501
2. Go to "🔬 Single Analysis" tab
3. Enter mutation: `BRCA1_A123T`
4. Click "Analyze"
5. View results

### Via Python SDK
```python
from gmip.services.intelligence_engine import IntelligenceEngine

engine = IntelligenceEngine()
result = engine.analyze_single("BRCA1_A123T", include_experiments=True)

print(f"Pathogenicity: {result['prediction']['pathogenicity']:.2f}")
print(f"Diseases: {[d['disease'] for d in result['diseases']]}")
```

## Available Mutations (Demo)

```
BRCA1_A123T
BRCA2_Y589F
TP53_R248Q
EGFR_L858R
KRAS_G12V
MYC_P1L
PTEN_R45Q
APC_K75N
STK11_D194N
PIK3CA_H1047R
```

## System Status

Check system health:
```bash
# Health check
curl http://localhost:8000/health

# Metrics
curl http://localhost:8000/metrics

# Model health report
curl http://localhost:8000/model-health
```

## Troubleshooting

### Port already in use
```bash
# Find process on port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
python -m uvicorn gmip.api.main:app --port 9000
```

### Import errors
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Clear cache
rm -rf __pycache__ .pytest_cache

# Test imports
python -c "from gmip.services.intelligence_engine import IntelligenceEngine; print('OK')"
```

### Streamlit can't connect to API
1. Make sure API is running (check http://localhost:8000/health)
2. In Streamlit UI settings, set API URL to `http://localhost:8000`
3. Check firewall rules

## Next Steps

1. **Read ARCHITECTURE.md** - Understand system design
2. **Explore /docs** - Interactive API documentation
3. **Try batch analysis** - Process multiple mutations
4. **Review feedback loop** - Submit corrections for learning
5. **Check metrics** - Monitor system health

## Support

- **API Docs**: http://localhost:8000/docs
- **README.md**: Full documentation
- **ARCHITECTURE.md**: System design
- **Issues**: Check logs in `./logs/`

---

**GMIP is ready to use!** 🧬✨
