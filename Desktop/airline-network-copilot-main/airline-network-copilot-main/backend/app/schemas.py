from typing import Optional, List, Literal
from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    """Request payload for the chat endpoint."""
    message: str = Field(..., examples=["Give me 3 route ideas from DFW to Europe."])
    model_config = ConfigDict(extra="forbid")


class RouteCandidate(BaseModel):
    """A single route recommendation (must match prompts/service schema)."""
    origin: str = Field(..., examples=["DFW"])
    destination: str = Field(..., examples=["FRA"])

    stage_length_category: str = Field(..., examples=["Long-haul"])
    target_segment: str = Field(..., examples=["Blended"])
    aircraft_fit: str = Field(..., examples=["787-9"])
    suggested_frequency: str = Field(..., examples=["4x weekly"])
    seasonality: str = Field(..., examples=["summer peak"])
    connectivity_role: str = Field(..., examples=["hub-feed"])
    rationale: str = Field(..., examples=["Strong O&D + connectivity opportunity..."])

    risks: List[str] = Field(default_factory=list, examples=[["slots", "yield dilution"]])

    confidence: Literal["High", "Medium", "Low"] = Field(default="Medium")
    iata_code_confidence: Literal["High", "Medium", "Low"] = Field(default="Low")

    model_config = ConfigDict(extra="forbid")


class ChatResponse(BaseModel):
    """Structured response payload for the chat endpoint."""
    answer: Optional[str] = Field(
        default=None,
        examples=["Here are 3 route ideas from DFW to Europe..."],
        description="Optional natural-language summary.",
    )

    route_candidates: List[RouteCandidate] = Field(default_factory=list, description="Ranked route candidates.")
    assumptions: List[str] = Field(default_factory=list, description="Assumptions used by the model.")
    data_needed: List[str] = Field(default_factory=list, description="Data needed to validate recommendations.")
    next_steps: List[str] = Field(default_factory=list, description="Recommended next actions.")

    model_config = ConfigDict(extra="forbid")