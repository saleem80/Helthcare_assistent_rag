from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class FAQQuery(BaseModel):
    # Request model for FAQ queries
    question: str = Field(..., description="The user's question about the clinic")
    conversation_id: Optional[str] = Field(None, description="ID for conversation continuity")
    include_sources: bool = Field(True, description="Whether to include source information")


class SourceInfo(BaseModel):
    # Information about a source document
    content: str = Field(..., description="Content of the source document")
    category: str = Field(..., description="Category of the information")
    similarity_score: float = Field(..., description="Similarity score (0-1)")


class QualityValidation(BaseModel):
    # Quality validation metrics for the response
    quality_score: float = Field(..., description="Overall quality score (0-1)")
    checks: Dict[str, bool] = Field(..., description="Individual validation checks")
    passed_validation: bool = Field(..., description="Whether response passed quality validation")


class FAQResponse(BaseModel):
    # Response model for FAQ queries
    query: str = Field(..., description="The original query")
    response: str = Field(..., description="Generated response to the query")
    context_categories: List[str] = Field(..., description="Categories of information used")
    num_sources: int = Field(..., description="Number of sources used")
    quality_validation: Optional[QualityValidation] = Field(None, description="Response quality metrics")
    sources: Optional[List[SourceInfo]] = Field(None, description="Source documents used")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for continuity")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class HealthCheck(BaseModel):
    # Health check response
    status: str = Field(..., description="Health status")
    timestamp: datetime = Field(default_factory=datetime.now, description="Check timestamp")
    service: str = Field("FAQ RAG System", description="Service name")


class ErrorResponse(BaseModel):
    # Error response model
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")