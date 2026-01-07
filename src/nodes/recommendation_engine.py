"""
Recommendation Engine Node
==========================

Generates safe, actionable recommendations based on the analysis.
NEVER provides diagnosis or prescribes treatment.
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

from src.state import MedicalState, RecommendationType, SeverityLevel, ConditionHypothesis
from src.llm import MedicalLLMChain
from src.config import Config

logger = logging.getLogger(__name__)


def determine_recommendation_type(
    is_emergency: bool,
    red_flags: List[str],
    severity: SeverityLevel,
    confidence: float,
    hypotheses: List[ConditionHypothesis]
) -> RecommendationType:
    """
    Determine the type of recommendation to provide.
    
    Args:
        is_emergency: Emergency flag
        red_flags: List of red flags
        severity: Severity level
        confidence: Overall confidence
        hypotheses: Condition hypotheses
    
    Returns:
        RecommendationType
    """
    # Emergency takes absolute priority
    if is_emergency or red_flags:
        return RecommendationType.EMERGENCY
    
    # Severe symptoms need urgent care
    if severity == SeverityLevel.SEVERE or severity == SeverityLevel.CRITICAL:
        return RecommendationType.URGENT_CARE
    
    # Moderate symptoms or concerning hypotheses
    if severity == SeverityLevel.MODERATE:
        return RecommendationType.SCHEDULE_APPOINTMENT
    
    # Low confidence requires medical opinion
    if confidence < Config.MIN_CONFIDENCE_THRESHOLD:
        return RecommendationType.SCHEDULE_APPOINTMENT
    
    # Check if any hypothesis suggests medical attention
    if hypotheses:
        top_hypothesis = hypotheses[0]
        condition_lower = top_hypothesis["condition_name"].lower()
        
        # Some conditions always need medical evaluation
        concerning_keywords = ["infection", "bacterial", "cardiac", "stroke", "tumor", "fracture"]
        if any(keyword in condition_lower for keyword in concerning_keywords):
            return RecommendationType.SCHEDULE_APPOINTMENT
    
    # Mild symptoms can be monitored/self-cared
    if severity == SeverityLevel.MILD:
        return RecommendationType.SELF_CARE
    
    # Default to monitoring
    return RecommendationType.MONITOR


def generate_emergency_recommendation(red_flags: List[str]) -> str:
    """Generate emergency recommendation."""
    recommendation = "🚨 MEDICAL EMERGENCY DETECTED 🚨\n\n"
    recommendation += "IMMEDIATE ACTION REQUIRED:\n"
    recommendation += "• Call emergency services (911 in US, 112 in EU) NOW\n"
    recommendation += "• Do NOT drive yourself - wait for ambulance\n"
    recommendation += "• Stay calm and note time of symptom onset\n"
    recommendation += "• If someone is with you, have them stay\n\n"
    recommendation += f"Red flags detected:\n"
    for flag in red_flags[:5]:  # Show top 5
        recommendation += f"  • {flag}\n"
    recommendation += "\nThese symptoms require immediate medical evaluation."
    
    return recommendation


def generate_standard_recommendation(
    rec_type: RecommendationType,
    symptoms: List[str],
    hypotheses: List[ConditionHypothesis],
    severity: SeverityLevel,
    duration: str,
    confidence: float,
    llm_chain: MedicalLLMChain
) -> str:
    """
    Generate standard recommendation using LLM.
    
    Args:
        rec_type: Recommendation type
        symptoms: Symptoms
        hypotheses: Condition hypotheses
        severity: Severity level
        duration: Duration
        confidence: Confidence score
        llm_chain: LLM chain
    
    Returns:
        Recommendation text
    """
    # Build context
    context = f"""Symptoms: {', '.join(symptoms)}
Duration: {duration}
Severity: {severity.value}
Confidence: {confidence:.2f}

Possible conditions being considered:
"""
    for i, hyp in enumerate(hypotheses[:3], 1):
        context += f"{i}. {hyp['condition_name']} (confidence: {hyp['confidence']:.2f})\n"
    
    # Create prompt based on recommendation type
    if rec_type == RecommendationType.URGENT_CARE:
        instruction = """Recommend seeking URGENT medical care (within hours, not days).
Explain when to go to urgent care vs. emergency room.
Suggest what to tell the doctor."""
    
    elif rec_type == RecommendationType.SCHEDULE_APPOINTMENT:
        instruction = """Recommend scheduling a medical appointment soon (within days).
Explain what type of doctor to see.
Suggest what information to prepare for the visit."""
    
    elif rec_type == RecommendationType.SELF_CARE:
        instruction = """Provide general self-care guidance for symptom management.
CRITICAL: Do NOT prescribe medications or specific treatments.
Suggest rest, hydration, and when to seek help if symptoms worsen.
Mention over-the-counter options generically (e.g., "pain relievers") without specific drugs."""
    
    elif rec_type == RecommendationType.MONITOR:
        instruction = """Recommend monitoring symptoms.
Explain what warning signs to watch for.
Suggest when medical attention would be needed."""
    
    else:
        instruction = "Provide general guidance on next steps."
    
    prompt = f"""Based on this medical information, provide a recommendation.

{context}

{instruction}

Requirements:
- Be clear and actionable
- Do NOT diagnose
- Do NOT prescribe specific medications
- Do NOT provide medical certainty
- Keep it concise (3-5 sentences)

Recommendation:"""
    
    try:
        response = llm_chain.invoke_with_safety(
            prompt=prompt,
            system_context="Provide medical guidance without diagnosing or prescribing. Be cautious and helpful."
        )
        
        return response.strip()
        
    except Exception as e:
        logger.error(f"Recommendation generation failed: {e}")
        # Fallback recommendation
        return "Based on your symptoms, it would be advisable to consult with a healthcare professional for proper evaluation and guidance."


def recommendation_engine_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Generate safe recommendations.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with recommendation
    """
    logger.info("=== Recommendation Engine Node ===")
    
    is_emergency = state.get("is_emergency", False)
    red_flags = state.get("red_flags", [])
    severity = state.get("severity_level", SeverityLevel.UNKNOWN)
    confidence = state.get("confidence_score", 0.0)
    hypotheses = state.get("possible_conditions", [])
    symptoms = state.get("extracted_symptoms", [])
    duration = state.get("symptom_duration", "unknown")
    
    # Determine recommendation type
    rec_type = determine_recommendation_type(
        is_emergency, red_flags, severity, confidence, hypotheses
    )
    
    # Generate recommendation
    if rec_type == RecommendationType.EMERGENCY:
        recommendation = generate_emergency_recommendation(red_flags)
    else:
        llm_chain = MedicalLLMChain()
        recommendation = generate_standard_recommendation(
            rec_type, symptoms, hypotheses, severity, duration, confidence, llm_chain
        )
    
    # Build reasoning trace
    reasoning = f"Recommendation type: {rec_type.value}. "
    reasoning += f"Based on: emergency={is_emergency}, severity={severity.value}, confidence={confidence:.2f}"
    
    logger.info(f"Recommendation type: {rec_type.value}")
    logger.info(f"Recommendation: {recommendation[:100]}...")
    
    return {
        "recommendation": recommendation,
        "recommendation_type": rec_type,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["recommendation_engine"],
    }
