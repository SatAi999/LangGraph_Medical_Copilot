"""
Medical State Schema for Clinical Decision Co-Pilot
====================================================

Defines the strongly-typed state that flows through the LangGraph nodes.
This ensures type safety, auditability, and explainability.
"""

from typing import TypedDict, List, Optional, Dict, Any
from enum import Enum


class SeverityLevel(str, Enum):
    """Medical severity classification"""
    UNKNOWN = "unknown"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"


class RecommendationType(str, Enum):
    """Types of recommendations the system can make"""
    EMERGENCY = "emergency"
    URGENT_CARE = "urgent_care"
    SCHEDULE_APPOINTMENT = "schedule_appointment"
    SELF_CARE = "self_care"
    MONITOR = "monitor"


class ConditionHypothesis(TypedDict):
    """Structured representation of a possible medical condition"""
    condition_name: str
    confidence: float  # 0.0 to 1.0
    reasoning: str
    supporting_symptoms: List[str]
    typical_duration: Optional[str]


class MedicalState(TypedDict):
    """
    Complete state for medical reasoning workflow.
    
    This state is passed through all LangGraph nodes and accumulates
    information at each step. Every field is traceable for audit purposes.
    """
    
    # ========== INPUT ==========
    user_input: str
    conversation_history: List[Dict[str, str]]
    
    # ========== EXTRACTED INFORMATION ==========
    extracted_symptoms: List[str]
    symptom_duration: Optional[str]
    severity_level: SeverityLevel
    patient_context: Dict[str, Any]  # age group, gender if mentioned, etc.
    
    # ========== SAFETY CRITICAL ==========
    red_flags: List[str]
    is_emergency: bool
    
    # ========== REASONING ==========
    followup_questions: List[str]
    possible_conditions: List[ConditionHypothesis]
    confidence_score: float  # Overall confidence (0.0 to 1.0)
    reasoning_trace: List[str]  # Explainability trace
    
    # ========== OUTPUT ==========
    recommendation: str
    recommendation_type: RecommendationType
    disclaimer: str
    
    # ========== METADATA ==========
    node_execution_order: List[str]  # Track which nodes executed
    timestamp: str
    requires_followup: bool


class NodeOutput(TypedDict):
    """Standard output format for all nodes"""
    updated_state: Dict[str, Any]
    reasoning: str
    node_name: str


# Red flag patterns for emergency detection
CRITICAL_RED_FLAGS = {
    "cardiac": [
        "chest pain",
        "severe chest pain",
        "pain radiating to arm",
        "pain radiating to jaw",
        "crushing chest pain",
        "tightness in chest",
    ],
    "neurological": [
        "sudden severe headache",
        "worst headache of life",
        "paralysis",
        "weakness on one side",
        "facial drooping",
        "slurred speech",
        "confusion",
        "loss of consciousness",
        "seizure",
        "vision loss",
        "double vision",
    ],
    "respiratory": [
        "severe difficulty breathing",
        "can't breathe",
        "gasping for air",
        "blue lips",
        "blue skin",
        "choking",
    ],
    "bleeding": [
        "severe bleeding",
        "uncontrolled bleeding",
        "coughing blood",
        "vomiting blood",
        "blood in stool",
    ],
    "trauma": [
        "head injury",
        "severe trauma",
        "broken bones",
        "severe burn",
    ],
    "abdominal": [
        "severe abdominal pain",
        "sudden severe stomach pain",
        "rigid abdomen",
    ],
    "other": [
        "severe allergic reaction",
        "anaphylaxis",
        "swelling of throat",
        "fever above 103",
        "fever above 39",
        "high fever with rash",
        "severe dehydration",
    ]
}


# Symptom normalization mapping
SYMPTOM_ALIASES = {
    "headache": ["head pain", "head ache", "migraine", "head hurts"],
    "fever": ["high temperature", "feeling hot", "chills", "elevated temperature"],
    "nausea": ["feeling sick", "queasy", "upset stomach"],
    "vomiting": ["throwing up", "being sick", "puking"],
    "diarrhea": ["loose stool", "watery stool", "frequent bowel movements"],
    "cough": ["coughing", "hacking"],
    "fatigue": ["tired", "exhausted", "weakness", "no energy", "lethargic"],
    "dizziness": ["dizzy", "lightheaded", "vertigo", "spinning"],
    "shortness of breath": ["difficulty breathing", "breathless", "can't catch breath"],
    "chest pain": ["chest discomfort", "chest pressure", "tight chest"],
}
