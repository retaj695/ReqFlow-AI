

from pydantic import BaseModel, Field
from typing import List, Literal


# Project Overview
class ProjectOverview(BaseModel):
    name: str = ""
    description: str = ""


# Stakeholders
class Stakeholder(BaseModel):
    name: str
    role: str = ""


# Functional and Non-Functional Requirements
class Requirement(BaseModel):
    id: str
    description: str
    priority: Literal["High", "Medium", "Low"] = "Medium"
    source: Literal["client", "ai_suggestion"]
    confirmation_status: Literal[
        "confirmed", "pending_confirmation"
    ] = "pending_confirmation"


# Technical Constraints
class TechnicalConstraint(BaseModel):
    description: str
    source: Literal["client", "ai_suggestion"]
    confirmation_status: Literal[
        "confirmed", "pending_confirmation"
    ] = "pending_confirmation"


# Correction
class Correction(BaseModel):
    action: Literal["update", "delete", "add", "none"] = "none"

    requirement_type: Literal[
        "functional",
        "non_functional",
        "technical_constraint"
    ] | None = None

    requirement_id: str | None = None
    description: str = ""
    needs_clarification: bool = False
    clarification_question: str = ""


# Main Requirements Data
class RequirementData(BaseModel):
    project_overview: ProjectOverview = Field(
        default_factory=ProjectOverview
    )

    stakeholders: List[Stakeholder] = Field(
        default_factory=list
    )

    functional_requirements: List[Requirement] = Field(
        default_factory=list
    )

    non_functional_requirements: List[Requirement] = Field(
        default_factory=list
    )

    technical_constraints: List[TechnicalConstraint] = Field(
        default_factory=list
    )

    missing_fields: List[str] = Field(
        default_factory=list
    )

    open_questions: List[str] = Field(
        default_factory=list
    )

    correction: Correction = Field(
        default_factory=Correction
    )
