"""Pydantic models for API request/response validation."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class MutationInput(BaseModel):
    """Single mutation input."""
    mutation: str = Field(..., description="Mutation string (e.g., 'BRCA1_A123T')")


class MutationBatchInput(BaseModel):
    """Batch mutation input."""
    mutations: List[str] = Field(..., description="List of mutation strings")


class PrioritizeInput(BaseModel):
    """Prioritization input."""
    mutations: List[str] = Field(..., description="List of mutation strings")
    top_k: int = Field(10, ge=1, le=100, description="Return top K mutations")


class DiseaseAssociationInput(BaseModel):
    """Disease association input."""
    gene: str = Field(..., description="Gene name")


class FeedbackInput(BaseModel):
    """Feedback submission input."""
    mutation: str = Field(..., description="Mutation identifier")
    is_correct: Optional[bool] = Field(None, description="Whether prediction was correct")
    notes: Optional[str] = Field(None, description="Optional feedback notes")


class ResearchAnalysisInput(BaseModel):
    """Research analysis input for batch + comparative analysis."""
    mutations: List[str] = Field(..., description="List of mutations")
    include_prioritization: bool = Field(True, description="Include prioritization")
    include_experiments: bool = Field(True, description="Include experiment simulations")


class ExperimentInput(BaseModel):
    """Experiment simulation input."""
    mutation: str = Field(..., description="Mutation string")
    gene: str = Field(..., description="Gene name")


# Response models

class PredictionResponse(BaseModel):
    """Mutation prediction response."""
    mutation: str
    gene: str
    pathogenicity: float
    composite_score: float
    confidence: float
    uncertainty: Optional[float] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "mutation": "BRCA1_A123T",
                "gene": "BRCA1",
                "pathogenicity": 0.87,
                "composite_score": 0.82,
                "confidence": 0.91,
                "uncertainty": 0.05,
            }
        }


class DiseaseAssociation(BaseModel):
    """Disease association."""
    disease: str
    confidence: float
    pubmed_count: int


class FullAnalysisResponse(BaseModel):
    """Full analysis response."""
    query_id: str
    mutation: str
    gene: str
    pathogenicity: float
    composite_score: float
    confidence: float
    diseases: List[DiseaseAssociation]
    explanation: Dict[str, Any]
    noncoding: Dict[str, Any]
    experiments: Optional[Dict[str, Any]] = None


class MetricsResponse(BaseModel):
    """System metrics response."""
    timestamp: str
    total_queries: int
    avg_latency_ms: float
    accuracy: float
    concept_drift_detected: bool
    feedback_items: int
    cache_hit_rate: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    services: Dict[str, str]


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    details: Optional[str] = None
    query_id: Optional[str] = None
