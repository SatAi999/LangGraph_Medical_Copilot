"""
Follow-Up Question Generator Node
==================================

Generates clarifying questions to gather more information.
Only asks questions that are medically relevant and not already answered.
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

from src.state import MedicalState, SeverityLevel
from src.llm import MedicalLLMChain
from src.config import Config

logger = logging.getLogger(__name__)


def generate_followup_questions(
    symptoms: List[str],
    duration: str,
    severity: SeverityLevel,
    patient_context: Dict[str, Any],
    conversation_history: List[Dict[str, str]],
    llm_chain: MedicalLLMChain
) -> List[str]:
    """
    Generate medically relevant follow-up questions.
    
    Args:
        symptoms: Extracted symptoms
        duration: Symptom duration
        severity: Severity level
        patient_context: Patient demographic context
        conversation_history: Previous conversation
        llm_chain: LLM chain
    
    Returns:
        List of follow-up questions
    """
    # Don't ask questions if we already have sufficient information
    if not symptoms:
        return ["Could you describe what symptoms you're experiencing?"]
    
    # Build context for LLM
    context = f"""Current information:
- Symptoms: {', '.join(symptoms)}
- Duration: {duration}
- Severity: {severity.value}

Previous conversation: {len(conversation_history)} exchanges
"""
    
    prompt = f"""You are a medical assistant gathering information. Based on the current information, ask 1-2 specific follow-up questions to better understand the patient's condition.

{context}

Ask about:
- Missing duration if unknown
- Missing severity if unknown  
- Related symptoms that would help narrow down the condition
- Factors that could help differentiate between similar conditions

Keep questions simple, clear, and medically relevant. Number each question.

Questions:"""
    
    try:
        response = llm_chain.invoke_with_safety(
            prompt=prompt,
            system_context="Generate concise medical follow-up questions."
        )
        
        # Parse questions
        questions = []
        for line in response.split("\n"):
            line = line.strip()
            # Remove numbering and clean
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                question = line.lstrip("0123456789.-•) ").strip()
                if question and "?" in question:
                    questions.append(question)
        
        # Limit to 2 questions max
        return questions[:2]
        
    except Exception as e:
        logger.error(f"Follow-up generation failed: {e}")
        # Fallback questions based on what's missing
        fallback = []
        if duration == "unknown":
            fallback.append("How long have you been experiencing these symptoms?")
        if severity == SeverityLevel.UNKNOWN:
            fallback.append("How would you rate the severity - mild, moderate, or severe?")
        if not fallback:
            fallback.append("Are you experiencing any other symptoms?")
        
        return fallback[:2]


def followup_generator_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Generate follow-up questions.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with follow-up questions
    """
    logger.info("=== Follow-Up Generator Node ===")
    
    symptoms = state.get("extracted_symptoms", [])
    duration = state.get("symptom_duration", "unknown")
    severity = state.get("severity_level", SeverityLevel.UNKNOWN)
    patient_context = state.get("patient_context", {})
    conversation_history = state.get("conversation_history", [])
    
    # Check if we need follow-up questions
    needs_followup = False
    reasons = []
    
    # Don't ask if we've already had enough exchanges
    if len(conversation_history) >= 4:
        needs_followup = False
        reasons.append("Sufficient exchanges completed")
    # No symptoms at all
    elif not symptoms:
        needs_followup = True
        reasons.append("No symptoms identified")
    # Single symptom with missing info
    elif len(symptoms) == 1 and (duration == "unknown" or severity == SeverityLevel.UNKNOWN):
        needs_followup = True
        reasons.append("Need more details for single symptom")
    # Two symptoms but missing duration AND severity
    elif len(symptoms) == 2 and duration == "unknown" and severity == SeverityLevel.UNKNOWN:
        needs_followup = True
        reasons.append("Missing timeline and severity information")
    
    # Generate questions if needed
    if needs_followup and len(conversation_history) < Config.MAX_FOLLOWUP_QUESTIONS * 2:
        llm_chain = MedicalLLMChain()
        questions = generate_followup_questions(
            symptoms, duration, severity, patient_context,
            conversation_history, llm_chain
        )
        requires_followup = len(questions) > 0
    else:
        questions = []
        requires_followup = False
    
    # Build reasoning trace
    if requires_followup:
        reasoning = f"Generated {len(questions)} follow-up question(s). Reasons: {', '.join(reasons)}"
        logger.info(f"⚠️ FOLLOW-UP REQUIRED: {len(questions)} questions generated")
        logger.info(f"⚠️ Setting requires_followup=True")
    else:
        reasoning = "Sufficient information gathered. Proceeding to condition hypothesis."
        logger.info("✓ No follow-up needed, proceeding to diagnosis")
    
    logger.info(f"Follow-up needed: {requires_followup}")
    logger.info(f"Questions: {questions}")
    
    result = {
        "followup_questions": questions,
        "requires_followup": requires_followup,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["followup_generator"],
    }
    
    logger.info(f"⚠️ RETURNING requires_followup={result['requires_followup']}, questions={result['followup_questions']}")
    
    return result
