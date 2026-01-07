"""
LangGraph Orchestration
=======================

Defines the clinical reasoning workflow graph with conditional edges.
This is the core orchestration engine for the medical decision support system.
"""

import logging
from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
from src.state import MedicalState, RecommendationType
from src.nodes import (
    symptom_extraction_node,
    red_flag_detection_node,
    followup_generator_node,
    condition_hypothesis_node,
    confidence_calibration_node,
    recommendation_engine_node,
    disclaimer_node,
)

logger = logging.getLogger(__name__)


# ============= ROUTING FUNCTIONS =============

def route_after_red_flags(state: MedicalState) -> Literal["emergency", "followup"]:
    """
    Route after red flag detection.
    
    If emergency detected, skip to recommendation.
    Otherwise, check if follow-up needed.
    
    Args:
        state: Current medical state
    
    Returns:
        Next node name
    """
    is_emergency = state.get("is_emergency", False)
    red_flags = state.get("red_flags", [])
    
    if is_emergency or red_flags:
        logger.info("🚨 Emergency detected - routing to emergency response")
        return "emergency"
    else:
        logger.info("No emergency - routing to follow-up check")
        return "followup"


def route_after_followup(state: MedicalState) -> Literal["wait_for_user", "hypothesis"]:
    """
    Route after follow-up generation.
    
    If follow-up questions generated, wait for user response.
    Otherwise, proceed to hypothesis generation.
    
    Args:
        state: Current medical state
    
    Returns:
        Next node name
    """
    requires_followup = state.get("requires_followup", False)
    followup_questions = state.get("followup_questions", [])
    
    if requires_followup and followup_questions:
        logger.info("📝 Follow-up questions generated - waiting for user input")
        return "wait_for_user"
    else:
        logger.info("Sufficient information - proceeding to hypothesis")
        return "hypothesis"


def should_continue_to_recommendation(state: MedicalState) -> Literal["recommendation", "end"]:
    """
    Check if we should generate recommendation or end early.
    
    Args:
        state: Current medical state
    
    Returns:
        Next node name or END
    """
    hypotheses = state.get("possible_conditions", [])
    
    if hypotheses:
        return "recommendation"
    else:
        logger.warning("No hypotheses generated - ending early")
        return "end"


# ============= GRAPH CONSTRUCTION =============

def create_medical_reasoning_graph() -> StateGraph:
    """
    Create the LangGraph workflow for medical reasoning.
    
    Graph Structure:
    
    START
      ↓
    Symptom Extraction
      ↓
    Red Flag Detection
      ↓
    [Emergency?] ─YES→ Emergency Response → Disclaimer → END
      ↓ NO
    Follow-Up Generator
      ↓
    [Need Follow-Up?] ─YES→ WAIT (return to user) → [User responds] → Symptom Extraction
      ↓ NO
    Condition Hypothesis
      ↓
    Confidence Calibration
      ↓
    Recommendation Engine
      ↓
    Disclaimer
      ↓
    END
    
    Returns:
        Configured StateGraph
    """
    # Initialize graph with state schema
    workflow = StateGraph(MedicalState)
    
    # ============= ADD NODES =============
    
    workflow.add_node("symptom_extraction", symptom_extraction_node)
    workflow.add_node("red_flag_detection", red_flag_detection_node)
    workflow.add_node("followup_generator", followup_generator_node)
    workflow.add_node("condition_hypothesis", condition_hypothesis_node)
    workflow.add_node("confidence_calibration", confidence_calibration_node)
    workflow.add_node("recommendation_engine", recommendation_engine_node)
    workflow.add_node("disclaimer", disclaimer_node)
    
    # Emergency response node (same as recommendation but guaranteed emergency type)
    workflow.add_node("emergency_response", recommendation_engine_node)
    
    # ============= ADD EDGES =============
    
    # Start → Symptom Extraction
    workflow.set_entry_point("symptom_extraction")
    
    # Symptom Extraction → Red Flag Detection (always)
    workflow.add_edge("symptom_extraction", "red_flag_detection")
    
    # Red Flag Detection → [Conditional]
    workflow.add_conditional_edges(
        "red_flag_detection",
        route_after_red_flags,
        {
            "emergency": "emergency_response",
            "followup": "followup_generator"
        }
    )
    
    # Emergency Response → Disclaimer → END
    workflow.add_edge("emergency_response", "disclaimer")
    
    # Follow-Up Generator → [Conditional]
    workflow.add_conditional_edges(
        "followup_generator",
        route_after_followup,
        {
            "wait_for_user": END,  # Return control to user
            "hypothesis": "condition_hypothesis"
        }
    )
    
    # Condition Hypothesis → Confidence Calibration
    workflow.add_edge("condition_hypothesis", "confidence_calibration")
    
    # Confidence Calibration → Recommendation Engine
    workflow.add_edge("confidence_calibration", "recommendation_engine")
    
    # Recommendation Engine → Disclaimer
    workflow.add_edge("recommendation_engine", "disclaimer")
    
    # Disclaimer → END (always final)
    workflow.add_edge("disclaimer", END)
    
    logger.info("Medical reasoning graph constructed successfully")
    
    return workflow


def compile_medical_graph():
    """
    Compile the medical reasoning graph.
    
    Returns:
        Compiled graph ready for execution
    """
    workflow = create_medical_reasoning_graph()
    compiled_graph = workflow.compile()
    
    logger.info("Medical reasoning graph compiled successfully")
    
    return compiled_graph


# ============= HELPER FUNCTIONS =============

def initialize_state(user_input: str, conversation_history: list = None) -> MedicalState:
    """
    Initialize a new medical state from user input.
    
    Args:
        user_input: User's symptom description
        conversation_history: Previous conversation if continuing
    
    Returns:
        Initialized MedicalState
    """
    from src.state import SeverityLevel, RecommendationType
    from datetime import datetime
    
    state: MedicalState = {
        "user_input": user_input,
        "conversation_history": conversation_history or [],
        "extracted_symptoms": [],
        "symptom_duration": None,
        "severity_level": SeverityLevel.UNKNOWN,
        "patient_context": {},
        "red_flags": [],
        "is_emergency": False,
        "followup_questions": [],
        "possible_conditions": [],
        "confidence_score": 0.0,
        "reasoning_trace": [],
        "recommendation": "",
        "recommendation_type": RecommendationType.MONITOR,
        "disclaimer": "",
        "node_execution_order": [],
        "timestamp": datetime.now().isoformat(),
        "requires_followup": False,
    }
    
    return state


def run_medical_reasoning(user_input: str, conversation_history: list = None) -> MedicalState:
    """
    Run the complete medical reasoning workflow.
    
    Args:
        user_input: User's symptom description
        conversation_history: Previous conversation context
    
    Returns:
        Final medical state with recommendations
    """
    logger.info(f"Starting medical reasoning for input: {user_input[:50]}...")
    
    # Initialize state
    initial_state = initialize_state(user_input, conversation_history)
    
    # Compile graph
    graph = compile_medical_graph()
    
    # Run graph
    try:
        final_state = graph.invoke(initial_state)
        logger.info("Medical reasoning completed successfully")
        logger.info(f"Nodes executed: {final_state.get('node_execution_order', [])}")
        return final_state
        
    except Exception as e:
        logger.error(f"Medical reasoning failed: {e}")
        raise


def get_graph_visualization() -> str:
    """
    Get ASCII visualization of the graph structure.
    
    Returns:
        ASCII art representation of the graph
    """
    viz = """
    Medical Reasoning Graph Workflow
    ================================
    
    START
      │
      ▼
    ┌─────────────────────┐
    │ Symptom Extraction  │
    └──────────┬──────────┘
               │
               ▼
    ┌─────────────────────┐
    │ Red Flag Detection  │
    └──────────┬──────────┘
               │
          [Emergency?]
               │
        ┌──────┴──────┐
        │             │
    [YES]           [NO]
        │             │
        ▼             ▼
    ┌─────────┐  ┌──────────────┐
    │Emergency│  │Follow-Up Gen.│
    │Response │  └──────┬───────┘
    └────┬────┘         │
         │        [Need Follow-Up?]
         │              │
         │        ┌─────┴─────┐
         │        │           │
         │      [YES]        [NO]
         │        │           │
         │        ▼           ▼
         │    ┌──────┐   ┌──────────┐
         │    │RETURN│   │Condition │
         │    │ USER │   │Hypothesis│
         │    └──────┘   └─────┬────┘
         │                     │
         │                     ▼
         │              ┌─────────────┐
         │              │ Confidence  │
         │              │ Calibration │
         │              └──────┬──────┘
         │                     │
         │                     ▼
         │              ┌──────────────┐
         │              │Recommendation│
         │              │    Engine    │
         │              └──────┬───────┘
         │                     │
         └─────────────────────┘
                       │
                       ▼
                ┌─────────────┐
                │ Disclaimer  │
                └──────┬──────┘
                       │
                       ▼
                      END
    """
    return viz
