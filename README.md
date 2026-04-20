# GMIP - Genetic Mutation Intelligence Platform

## Overview

GMIP is a **pharma-grade, enterprise-ready AI platform** for genomic mutation analysis. It combines deep learning, multi-factor scoring, and explainability to deliver actionable insights for genetics research and precision medicine.

### Key Features

 **Pathogenicity Prediction** - ML-based mutation impact assessment (PyTorch)  
 **Multi-Factor Scoring** - Composite risk scoring (35% pathogenicity + 25% expression + 20% pathway + 15% conservation + 5% clinical)  
 **Disease Mapping** - Link mutations to associated diseases with confidence scores  
 **Non-Coding Analysis** - Regulatory element detection, TF binding site prediction  
 **Explainability Engine** - Human-readable biological interpretations  
 **Experiment Simulation** - Rational hypothesis generation, experimental design  
 **Batch Processing** - Scale to hundreds of mutations simultaneously  
 **Advanced Feedback Loop** - Concept drift detection, retraining triggers  
 **Enterprise Features** - Traceability, audit logging, model versioning, confidence calibration  
 **Research Dashboard** - Streamlit UI with visualization & export  

---

## Project Structure

```
gmip/
├── api/                      # FastAPI application (8 endpoints)
├── models/                   # ML models (MutationPredictor, multi-factor scoring)
├── services/                 # Core services (predictor, prioritizer, mapper, etc.)
├── feedback/                 # Feedback loop & learning (manager, simulator, analyzer)
├── data/                     # Data utilities (preprocessing, loader, gene_database)
├── metrics/                  # System observability (metrics_engine)
├── workflow/                 # Workflow orchestration (pipeline_manager, aggregator)
├── frontend/                 # Streamlit research dashboard
├── utils/                    # Configuration, logging, device management, caching
├── traceability/             # Audit trails (trace_engine)
├── audit/                    # Compliance logging (audit_logger)
├── lineage/                  # Data lineage tracking
├── versioning/               # Model registry & versioning
├── confidence/               # Confidence calibration
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container image
├── docker-compose.yml        # Multi-container orchestration
└── README.md                 # This file
```

---

## System Architecture

```
┌─────────────────┐         ┌──────────────────┐
│  Research UI    │         │   FastAPI Backend │
│  (Streamlit)    │◄────────┤   (8 endpoints)   │
└─────────────────┘         └────────┬──────────┘
                                    │
                        ┌───────────┴────────────┐
                        │                        │
                   ┌────▼────────┐    ┌──────────▼─────┐
                   │ Intelligence  │    │ Feedback Loop  │
                   │   Engine      │    │ & Learning     │
                   └────┬──────────┘    └────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
    ┌───▼──────┐  ┌────▼─────┐  ┌─────▼─────┐
    │ Predictor │  │Prioritizer│  │   Disease │
    │  Service  │  │ Service   │  │   Mapper  │
    └───────────┘  └───────────┘  └───────────┘
        │               │               │
    ┌───▼──────┐  ┌────▼─────┐  ┌─────▼─────┐
    │ML Model  │  │Multi-Factor│ │ Non-Coding│
    │(PyTorch) │  │  Scoring   │ │ Analyzer  │
    └──────────┘  └────────────┘ └───────────┘

Enterprise Layer:
├─ Traceability Engine (audit trails)
├─ Audit Logger (21 CFR Part 11 ready)
├─ Data Lineage (source attribution)
├─ Model Versioning (reproducibility)
└─ Confidence Calibration (uncertainty quantification)
```

---

## Installation

### Prerequisites
- Python 3.10+
- Docker & Docker Compose (optional)
- WSL2/Ubuntu 20.04+ (for Windows users)

### Local Setup (Ubuntu/WSL2)

```bash
# Clone repository
cd /home/tushar/gmip

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Quick system test
python -m gmip
```

### Docker Setup (Recommended)

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

---

## Running the System

### option 1: Backend API Only

```bash
# Terminal 1: Start API
python -m uvicorn gmip.api.main:app --host 0.0.0.0 --port 8000 --reload

# API available at: http://localhost:8000
# Swagger docs: http://localhost:8000/docs
```

### Option 2: Backend + Frontend

```bash
# Terminal 1: Start API
python -m uvicorn gmip.api.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Start Streamlit UI
streamlit run gmip/frontend/app.py

# Streamlit available at: http://localhost:8501
```

### Option 3: Docker (All-in-One)

```bash
docker-compose up -d
# API: http://localhost:8000
# Frontend: http://localhost:8501
```

---

## API Endpoints

### Core Analysis
- `POST /predict-mutation` - Pathogenicity prediction
- `POST /prioritize` - Mutation prioritization (multi-factor ranking)
- `POST /disease-association` - Disease mapping
- `POST /full-analysis` - Complete single mutation analysis

### Research
- `POST /research-analysis` - Batch analysis with prioritization
- `POST /experiment` - Experiment simulation & hypothesis generation
- `POST /decision-support` - Clinical decision recommendations

### System
- `GET /health` - Health check
- `GET /metrics` - System metrics snapshot
- `GET /model-health` - Detailed model health report

### Feedback
- `POST /feedback` - Submit feedback on predictions

---

## Example Usage

### Single Mutation Analysis

```bash
curl -X POST "http://localhost:8000/full-analysis" \
  -H "Content-Type: application/json" \
  -d '{"mutation": "BRCA1_A123T"}'
```

### Batch Analysis

```bash
curl -X POST "http://localhost:8000/research-analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "mutations": ["BRCA1_A123T", "TP53_R248Q", "EGFR_L858R"],
    "include_prioritization": true,
    "include_experiments": true
  }'
```

### Submit Feedback

```bash
curl -X POST "http://localhost:8000/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "mutation": "BRCA1_A123T",
    "is_correct": true
  }'
```

---

## Output Format

### Prediction Response
```json
{
  "mutation": "BRCA1_A123T",
  "gene": "BRCA1",
  "pathogenicity": 0.87,
  "composite_score": 0.82,
  "confidence": 0.91,
  "uncertainty": 0.05,
  "diseases": [
    {"disease": "Breast Cancer", "confidence": 0.95},
    {"disease": "Ovarian Cancer", "confidence": 0.93}
  ],
  "explanation": {
    "prediction_summary": "Likely Pathogenic",
    "explanation": "High-impact mutation affecting protein structure..."
  }
}
```

---

## Configuration

Edit `gmip/utils/config.py` to customize:

- **Model parameters** - embedding_dim, hidden_dim, num_layers
- **API settings** - host, port, workers, timeout
- **Thresholds** - pathogenicity cutoffs, confidence bounds
- **Scoring weights** - pathogenicity (35%), expression (25%), pathway (20%), conservation (15%), clinical (5%)

---

## Monitoring & Observability

### Metrics Dashboard
Access system metrics at: `http://localhost:8000/metrics`

### Model Health Report
```bash
curl http://localhost:8000/model-health
```

### Feedback Analytics
```python
from gmip.feedback.feedback_manager import FeedbackManager
fm = FeedbackManager()
print(fm.get_accuracy_stats())
print(fm.analyze_feedback_patterns())
```

---

## Enterprise Features

### ✅ Traceability
- Immutable audit trail for each analysis
- Complete data lineage tracking
- Pipeline step logging

### ✅ Audit Logging (21 CFR Part 11)
- API call logging
- Prediction recording
- Feedback submission logging

### ✅ Model Versioning
- Model registry
- Reproducibility via checksums
- Version tracking in outputs

### ✅ Confidence Calibration
- Bayesian uncertainty estimation
- 95% confidence intervals
- Empirical calibration

### ✅ Advanced Feedback Loop
- Feature importance analysis
- Concept drift detection
- Retraining triggers
- Accuracy per confidence band

---

## Development

### Running Tests
```bash
python -m pytest tests/
```

### Code Style
```bash
black gmip/
flake8 gmip/
```

---

## Performance

**Benchmark Results** (on test hardware):
- Single prediction: ~50ms
- Batch (100 mutations): ~3-5 seconds
- Model accuracy: ~87% (on validation set)
- Throughput: ~1,000 predictions/hour

---

## Troubleshooting

### API won't start
```bash
# Check port availability
lsof -i :8000

# Verify dependencies
pip install -r requirements.txt

# Check device
python -c "from gmip.utils.device import device_manager; print(device_manager.get_device_info())"
```

### Streamlit connection issues
```bash
# Ensure API is running
curl http://localhost:8000/health

# Check Streamlit logs
```

### Model inference failing
```bash
# Check model checkpoint
ls -la gmip/models/checkpoints/

# Verify PyTorch installation
python -c "import torch; print(torch.cuda.is_available())"
```

---

## Citation

If you use GMIP in your research, please cite:

```bibtex
@software{gmip2024,
  title={GMIP: Genetic Mutation Intelligence Platform},
  year={2024},
  version={2.0.0},
  url={https://github.com/your-org/gmip}
}
```

---

## License

GMIP is licensed under the MIT License. See LICENSE file for details.

---

## Support & Contact

- **Issues**: GitHub Issues
- **Documentation**: See `/docs` folder
- **Email**: support@gmip.bio

---

## Acknowledgments

Built with PyTorch, FastAPI, Streamlit, and other open-source tools.

---

**GMIP v2.0.0** | Pharma-Grade Genomic AI Platform
