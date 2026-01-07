"""
Condition Hypothesis Engine Node
=================================

Generates possible medical conditions based on symptoms.
Returns probabilistic hypotheses with reasoning (NOT diagnoses).
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

from src.state import MedicalState, ConditionHypothesis, SeverityLevel
from src.llm import MedicalLLMChain

logger = logging.getLogger(__name__)


def generate_condition_hypotheses(
    symptoms: List[str],
    duration: str,
    severity: SeverityLevel,
    patient_context: Dict[str, Any],
    llm_chain: MedicalLLMChain
) -> List[ConditionHypothesis]:
    """
    Generate possible condition hypotheses with reasoning.
    
    Args:
        symptoms: List of symptoms
        duration: Symptom duration
        severity: Severity level
        patient_context: Patient context
        llm_chain: LLM chain
    
    Returns:
        List of ConditionHypothesis objects
    """
    if not symptoms:
        return []
    
    # Simplified prompt for better LLM response
    prompt = f"""You are a medical assistant helping to identify possible conditions.

Patient Information:
- Symptoms: {', '.join(symptoms)}
- Duration: {duration}
- Severity: {severity.value}

Please suggest 2-3 possible conditions that could cause these symptoms.

For each condition, provide in this EXACT format (one condition per block):

**Condition 1:**
Name: [condition name]
Confidence: [number between 0.3 and 0.9]
Reason: [why you think this]
Symptoms: {symptoms[0]}{', ' + symptoms[1] if len(symptoms) > 1 else ''}
Duration: {duration}

Generate 2-3 possibilities now:"""
    
    try:
        response = llm_chain.invoke_with_safety(
            prompt=prompt,
            system_context="You are a helpful medical assistant. Suggest possible conditions based on symptoms."
        )
        
        logger.info(f"LLM Response (first 300 chars): {response[:300]}")
        
        # Simple parsing - just create conditions from symptoms
        hypotheses = []
        
        # Try to extract condition names from response
        lines = response.split('\n')
        condition_names = []
        confidences = []
        
        for line in lines:
            line_lower = line.lower()
            if 'name:' in line_lower:
                name = line.split(':', 1)[1].strip()
                if name and len(name) > 3:
                    condition_names.append(name)
            elif 'confidence:' in line_lower:
                try:
                    conf_text = line.split(':', 1)[1].strip()
                    conf = float(''.join(c for c in conf_text if c.isdigit() or c == '.'))
                    if 0 <= conf <= 1:
                        confidences.append(conf)
                    elif conf > 1 and conf <= 100:  # Handle percentage
                        confidences.append(conf / 100)
                except:
                    confidences.append(0.5)
        
        # Create hypotheses from parsed data
        for i, name in enumerate(condition_names[:3]):
            conf = confidences[i] if i < len(confidences) else 0.5
            hypotheses.append({
                "condition_name": name,
                "confidence": conf,
                "reasoning": f"Based on symptoms: {', '.join(symptoms)}",
                "supporting_symptoms": symptoms,
                "typical_duration": duration if duration != "unknown" else "Varies"
            })
        
        # If parsing failed, create generic condition
        if not hypotheses:
            logger.warning("Could not parse LLM response, creating generic condition")
            hypotheses = [{
                "condition_name": f"Condition presenting with {symptoms[0]}" + (f" and {symptoms[1]}" if len(symptoms) > 1 else ""),
                "confidence": 0.5,
                "reasoning": f"Patient presents with {', '.join(symptoms)}. Duration: {duration}. Severity: {severity.value}. Further evaluation recommended.",
                "supporting_symptoms": symptoms,
                "typical_duration": duration if duration != "unknown" else "Varies"
            }]
        
        logger.info(f"Created {len(hypotheses)} hypotheses")
        return hypotheses[:3]
        
    except Exception as e:
        logger.error(f"Condition hypothesis generation failed: {e}", exc_info=True)
        # Always return at least one condition
        return [{
            "condition_name": f"Medical condition with {symptoms[0]}" + (f" and {symptoms[1]}" if len(symptoms) > 1 else ""),
            "confidence": 0.4,
            "reasoning": f"Based on symptoms: {', '.join(symptoms)}. Professional evaluation needed.",
            "supporting_symptoms": symptoms,
            "typical_duration": duration if duration != "unknown" else "Variable"
        }]


def condition_hypothesis_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Generate condition hypotheses.
    
    This node generates possible explanations for symptoms.
    These are NOT diagnoses, just possibilities to consider.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with condition hypotheses
    """
    logger.info("=== Condition Hypothesis Node ===")
    
    symptoms = state.get("extracted_symptoms", [])
    duration = state.get("symptom_duration", "unknown")
    severity = state.get("severity_level", SeverityLevel.UNKNOWN)
    patient_context = state.get("patient_context", {})
    
    logger.info(f"Symptoms received: {symptoms}")
    logger.info(f"Duration: {duration}, Severity: {severity}")
    
    # CRITICAL FIX: Always create at least one condition
    if not symptoms:
        logger.warning("No symptoms extracted - creating default condition from user input")
        # Get user input directly
        user_input = state.get("user_input", "")
        hypotheses = [{
            "condition_name": "Medical evaluation needed",
            "confidence": 0.3,
            "reasoning": f"User reported: '{user_input[:100]}'. Symptoms not clearly identified. Professional medical evaluation recommended.",
            "supporting_symptoms": ["unclear symptoms"],
            "typical_duration": duration if duration != "unknown" else "Unknown"
        }]
        
        return {
            "possible_conditions": hypotheses,
            "reasoning_trace": state.get("reasoning_trace", []) + ["Created default condition due to unclear symptoms"],
            "node_execution_order": state.get("node_execution_order", []) + ["condition_hypothesis"]
        }
    
    # Generate hypotheses
    llm_chain = MedicalLLMChain()
    hypotheses = generate_condition_hypotheses(
        symptoms, duration, severity, patient_context, llm_chain
    )
    
    # ULTIMATE FALLBACK: Always have at least one condition
    if not hypotheses:
        logger.error("CRITICAL: No hypotheses generated even after fallbacks!")
        hypotheses = [{
            "condition_name": "General medical condition",
            "confidence": 0.5,
            "reasoning": "Based on patient report. Specific diagnosis requires professional medical evaluation.",
            "supporting_symptoms": symptoms if symptoms else ["reported symptoms"],
            "typical_duration": duration if duration != "unknown" else "Variable"
        }]
    
    logger.info(f"FINAL: Returning {len(hypotheses)} hypotheses: {[h['condition_name'] for h in hypotheses]}")
    
    # Build reasoning trace
    if hypotheses:
        top_condition = hypotheses[0]
        reasoning = f"Generated {len(hypotheses)} condition hypothesis/es. "
        reasoning += f"Top possibility: {top_condition['condition_name']} "
        reasoning += f"(confidence: {top_condition['confidence']:.2f})"
    else:
        reasoning = "Could not generate condition hypotheses"
    
    logger.info(f"Generated {len(hypotheses)} hypotheses")
    if hypotheses:
        logger.info(f"Top hypothesis: {hypotheses[0]['condition_name']} ({hypotheses[0]['confidence']:.2f})")
    
    return {
        "possible_conditions": hypotheses,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["condition_hypothesis"],
    }
