# GMIP Architecture Documentation

## System Design Overview

### Layers

#### 1. **Foundation Layer** (Phase 1)
- Configuration management (config.py)
- Structured logging (logger.py)
- Device management (device.py)
- Caching utilities (cache.py)
- Metrics engine (metrics_engine.py)

#### 2. **Data Processing Layer** (Phase 1)
- Mutation preprocessing & parsing
- Data loading and gene databases
- Tokenization for ML models

#### 3. **ML Model Layer** (Phase 2)
- **MutationPredictor**: 3-layer MLP with learnable embeddings
- **ModelPredictor**: Inference wrapper
- **UncertaintyEstimator**: MC Dropout-based uncertainty
- **MultiFactorScorer**: Composite scoring (5 factors)
- **RankingEngine**: Mutation ranking

#### 4. **Service Layer** (Phase 3)
1. **PredictorService** - Pathogenicity prediction with caching
2. **PrioritizerService** - Multi-factor ranking
3. **DiseaseMapper** - Gene-disease associations
4. **NonCodingAnalyzer** - Regulatory element analysis (TF binding sites)
5. **ExplainabilityEngine** - Human-readable explanations
6. **ExperimentSimulator** - Hypothesis generation & experimental design
7. **IntelligenceEngine** - Central orchestrator
8. **AnalysisPipeline** - End-to-end workflows

#### 5. **Feedback & Learning** (Phase 4)
- **FeedbackManager** - Feedback collection & storage
- **LearningSimulator** - Retraining simulation
- **PerformanceAnalyzer** - Model health monitoring

#### 6. **API Layer** (Phase 5)
- **FastAPI Application** - 8 RESTful endpoints
- **Pydantic Schemas** - Request/response validation
- **Error Handling** - Comprehensive error management

#### 7. **Workflow Layer** (Phase 6)
- **PipelineManager** - Checkpointing & recovery
- **ResultAggregator** - Post-processing & export

#### 8. **UI Layer** (Phase 7)
- **Streamlit Dashboard** - Interactive analysis interface
- 5 tabs: Single Analysis, Batch, Research, Feedback, Docs

#### 9. **Enterprise Layer** (Phase 10)
- **TraceEngine** - Immutable audit trails
- **AuditLogger** - Compliance logging (21 CFR Part 11)
- **DataLineage** - Source attribution & transformations
- **ModelRegistry** - Version tracking & reproducibility
- **ConfidenceCalibrator** - Uncertainty quantification

### Data Flow

```
User Input (Mutation String)
        ↓
[Preprocessing] (parse, tokenize)
        ↓
[ML Predictor] (PyTorch inference)
        ↓
[Multi-Factor Scorer] (5-component composite scoring)
        ↓
[Services Bundle]
├─ Disease Mapper
├─ Non-Coding Analyzer
├─ Explainability Engine
└─ Experiment Simulator
        ↓
[Metrics & Traceability]
├─ Metrics Engine
├─ Trace Engine
├─ Audit Logger
└─ Data Lineage
        ↓
[Cache & Result Aggregation]
        ↓
[API Response] (JSON)
        ↓
[UI Dashboard] OR [Direct API Consumer]
        ↓
[Feedback Loop]
├─ Feedback Manager (stores correction)
├─ Learning Simulator (triggers retraining)
└─ Performance Analyzer (monitors drift)
```

### Concurrency & Scalability

- **In-Memory Caching** - Fast cache for repeated queries
- **File-Based Caching** - Persistent cache across restarts
- **Batch Processing** - Efficient handling of 100+ mutations
- **Async API** - FastAPI async support
- **Multi-Worker** - Configurable Uvicorn workers
- **Metrics Tracking** - Latency per service

### Reliability & Observability

**Monitoring:**
- Query latency tracking (per service)
- Model accuracy by confidence band
- Concept drift detection
- Cache hit rate
- System health checks

**Compliance:**
- Immutable audit trails
- 21 CFR Part 11 ready logging
- Data lineage tracking
- Model versioning with checksums
- User attribution in logs

**Recovery:**
- Checkpoint-based recovery
- Graceful degradation  
- Comprehensive error handling
- Detailed logging for debugging

---

## Configuration Management

All settings in `utils/config.py`:

```python
# Model Architecture
embedding_dim: 64
hidden_dim: 128
num_layers: 3
dropout: 0.2

# API
host: "0.0.0.0"
port: 8000
workers: 4

# Scoring Weights
weight_pathogenicity: 0.35
weight_expression: 0.25
weight_pathway: 0.20
weight_conservation: 0.15
weight_clinical: 0.05

# Thresholds
pathogenicity_threshold_high: 0.7
concept_drift_threshold: 0.80
```

---

## Energy & Performance Optimization

- **Device Agnostic** - CPU, CUDA, MPS support
- **Model Quantization Ready** - Easy INT8 conversion
- **Efficient Inference** - Mean pooling, batch processing
- **Caching Strategy** - Reduces redundant computations
- **Lazy Loading** - On-demand service initialization

---

## Testing Strategy

**Unit Tests** - Test individual services
**Integration Tests** - End-to-end workflows
**Performance Tests** - Latency & throughput benchmarks
**Regression Tests** - Model reproducibility

---

## Deployment Options

1. **Local Development** - Python venv
2. **Docker Containers** - Single container
3. **Docker Compose** - Multi-container (API + UI)
4. **Kubernetes** - Production orchestration (future)
5. **Cloud Platforms** - AWS/GCP ready (future)

---

## API Response Schema

All endpoints return structured JSON:

```json
{
  "mutation": "BRCA1_A123T",
  "gene": "BRCA1",
  "pathogenicity": 0.87,
  "composite_score": 0.82,
  "confidence": 0.91,
  "diseases": [...],
  "explanation": {...},
  "experiment_simulation": {...},
  "trace_id": "trace_abc123...",
  "processing_time_ms": 125
}
```

---

## Error Handling

- **400 Bad Request** - Invalid input (malformed mutation)
- **500 Internal Error** - Service failure (caught & logged)
- **Health Checks** - Automatic service monitoring
- **Timeout Protection** - 300s default timeout
-  **Graceful Degradation** - Partial results on partial failures

---

## Security Considerations

- **Input Validation** - Pydantic schemas
- **Rate Limiting** - (Future: implement per endpoint)
- **CORS Configuration** - Configurable allowed origins
- **Audit Logging** - All predictions logged
- **No Sensitive Data** - Mock data, no real patient info

---

## Performance Metrics (Expected)

- Single prediction: 40-60ms
- Batch (100 mutations): 2-4s
- Model accuracy: 85-90%
- Cache hit rate: 30-50%
- API response time (p95): <200ms

---

## Future Enhancements

- [ ] Multi-user support with authentication
- [ ] Real-time model updates via feedback
- [ ] Integration with external databases (ClinVar, Ensembl)
- [ ] Advanced statistical analysis (Bayesian networks)
- [ ] Kubernetes deployment
- [ ] GraphQL endpoint
- [ ] Advanced visualization (3D protein structures)
- [ ] Collaborative workspace for research teams

---

*Generate this document from source code during build: `python -m gmip.docs`*
