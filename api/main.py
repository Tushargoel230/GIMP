"""FastAPI application for GMIP."""

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ..utils.logger import get_logger, gmip_logger
from ..utils.config import config
from ..utils.device import device_manager
from ..metrics.metrics_engine import metrics_engine
from ..services.intelligence_engine import IntelligenceEngine
from ..services.pipeline import AnalysisPipeline
from ..feedback.feedback_manager import FeedbackManager
from ..feedback.performance_analyzer import PerformanceAnalyzer
from ..feedback.learning_simulator import LearningSimulator
from .schemas import (
    MutationInput, MutationBatchInput, PrioritizeInput,
    DiseaseAssociationInput, FeedbackInput, ResearchAnalysisInput,
    ExperimentInput, PredictionResponse, FullAnalysisResponse,
    MetricsResponse, HealthResponse, ErrorResponse
)

logger = get_logger("gmip.api.main")

# Initialize FastAPI app
app = FastAPI(
    title="GMIP - Genetic Mutation Intelligence Platform",
    description="Pharma-grade AI platform for genomic mutation analysis",
    version="2.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
engine = IntelligenceEngine()
pipeline = AnalysisPipeline()
feedback_manager = FeedbackManager()
performance_analyzer = PerformanceAnalyzer(feedback_manager)
learning_simulator = LearningSimulator(feedback_manager)


# Dependency: get request ID
async def get_request_id() -> str:
    """Generate or get request ID."""
    return str(uuid.uuid4())


# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check(request_id: str = Depends(get_request_id)) -> HealthResponse:
    """Health check endpoint."""
    status = engine.get_system_status()
    return HealthResponse(
        status=status["status"],
        timestamp=datetime.utcnow().isoformat(),
        services=status["services"],
    )


# Metrics endpoint
@app.get("/metrics", response_model=MetricsResponse, tags=["System"])
async def get_metrics(request_id: str = Depends(get_request_id)) -> MetricsResponse:
    """Get system metrics snapshot."""
    metrics = metrics_engine.get_metrics_snapshot()
    return MetricsResponse(
        timestamp=metrics.timestamp,
        total_queries=metrics.total_queries,
        avg_latency_ms=metrics.avg_latency_ms,
        accuracy=metrics.model_accuracy,
        concept_drift_detected=metrics.concept_drift_detected,
        feedback_items=metrics.feedback_items,
        cache_hit_rate=metrics.cache_hit_rate,
    )


# Prediction endpoint
@app.post("/predict-mutation", response_model=PredictionResponse, tags=["Core"])
async def predict_mutation(
    input_data: MutationInput,
    request_id: str = Depends(get_request_id)
) -> PredictionResponse:
    """Predict pathogenicity for a single mutation."""
    try:
        prediction = engine.predictor.predict(input_data.mutation)
        
        if not prediction["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mutation: {prediction.get('error', 'Unknown error')}"
            )
        
        return PredictionResponse(**{k: v for k, v in prediction.items() if k in PredictionResponse.model_fields})
        
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Prioritization endpoint
@app.post("/prioritize", tags=["Core"])
async def prioritize(
    input_data: PrioritizeInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Prioritize mutations by risk score."""
    try:
        result = engine.prioritizer.prioritize(
            input_data.mutations,
            top_k=input_data.top_k
        )
        return result
        
    except Exception as e:
        logger.error(f"Prioritization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Disease association endpoint
@app.post("/disease-association", tags=["Core"])
async def disease_association(
    input_data: DiseaseAssociationInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Get disease associations for a gene."""
    try:
        result = engine.disease_mapper.get_diseases(input_data.gene)
        return result
        
    except Exception as e:
        logger.error(f"Disease mapping failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Full analysis endpoint
@app.post("/full-analysis", response_model=FullAnalysisResponse, tags=["Core"])
async def full_analysis(
    input_data: MutationInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Complete analysis for single mutation."""
    try:
        result = engine.analyze_single(input_data.mutation, include_experiments=True)
        
        if not result["valid"]:
            raise HTTPException(status_code=400, detail=result.get("error"))
        
        return result
        
    except Exception as e:
        logger.error(f"Full analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Research analysis endpoint (batch)
@app.post("/research-analysis", tags=["Research"])
async def research_analysis(
    input_data: ResearchAnalysisInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Batch research analysis with prioritization."""
    try:
        result = engine.analyze_batch(
            input_data.mutations,
            include_prioritization=input_data.include_prioritization,
            include_experiments=input_data.include_experiments
        )
        return result
        
    except Exception as e:
        logger.error(f"Research analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Experiment simulation endpoint
@app.post("/experiment", tags=["Research"])
async def simulate_experiment(
    input_data: ExperimentInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Simulate experimental design and outcomes."""
    try:
        # Get prediction first
        prediction = engine.predictor.predict(f"{input_data.gene}_{input_data.mutation}")
        
        if not prediction["valid"]:
            raise HTTPException(status_code=400, detail="Invalid mutation")
        
        result = engine.experiment_simulator.simulate(
            f"{input_data.gene}_{input_data.mutation}",
            input_data.gene,
            prediction
        )
        return result
        
    except Exception as e:
        logger.error(f"Experiment simulation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Feedback submission endpoint
@app.post("/feedback", tags=["Feedback"])
async def submit_feedback(
    input_data: FeedbackInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Submit feedback on a prediction."""
    try:
        # Get original prediction
        prediction = engine.predictor.predict(input_data.mutation)
        
        feedback_record = feedback_manager.submit_feedback(
            mutation=input_data.mutation,
            prediction=prediction,
            user_feedback="User feedback",
            is_correct=input_data.is_correct,
            notes=input_data.notes
        )
        
        # Check if retraining should be triggered
        should_retrain = learning_simulator.should_trigger_retraining()
        
        return {
            "status": "submitted",
            "feedback_record": feedback_record,
            "retraining_triggered": should_retrain,
            "current_accuracy": feedback_manager.get_accuracy_stats()["accuracy"],
        }
        
    except Exception as e:
        logger.error(f"Feedback submission failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Decision support endpoint
@app.post("/decision-support", tags=["Research"])
async def decision_support(
    input_data: MutationBatchInput,
    request_id: str = Depends(get_request_id)
) -> dict:
    """Get clinical decision support recommendations."""
    try:
        result = engine.analyze_batch(
            input_data.mutations,
            include_prioritization=True,
            include_experiments=True
        )
        
        # Generate recommendations
        ranked = result.get("prioritization", {}).get("ranked_mutations", [])
        
        recommendations = [
            {
                "rank": m["rank"],
                "mutation": m["mutation"],
                "recommendation": f"{'High priority for functional studies' if m['composite_score'] > 0.75 else 'Moderate priority investigation'}",
                "next_steps": [
                    "Review clinical literature",
                    "Consider experimental validation",
                    "Compare with population databases",
                ]
            }
            for m in ranked[:5]
        ]
        
        return {
            "analyses": result,
            "recommendations": recommendations,
        }
        
    except Exception as e:
        logger.error(f"Decision support failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Model health endpoint
@app.get("/model-health", tags=["System"])
async def model_health(request_id: str = Depends(get_request_id)) -> dict:
    """Get detailed model health report."""
    try:
        report = performance_analyzer.get_model_health_report()
        return report
        
    except Exception as e:
        logger.error(f"Health report failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Exception handling
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info("GMIP API starting up...")
    logger.info(f"Device: {device_manager.get_device_info()}")
    logger.info(f"Config: {config.to_dict()}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("GMIP API shutting down...")
    metrics_engine.dump_metrics()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.api.host,
        port=config.api.port,
        workers=config.api.workers,
        log_level=config.api.log_level.lower(),
    )
