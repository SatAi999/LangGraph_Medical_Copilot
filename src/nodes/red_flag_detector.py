"""
Red Flag Detection Node
========================

Detects medical emergency indicators that require immediate attention.
This is a SAFETY-CRITICAL node that can short-circuit the graph.
"""

import logging
from typing import Dict, Any, List, Tuple
from datetime import datetime

from src.state import MedicalState, CRITICAL_RED_FLAGS
from src.llm import MedicalLLMChain

logger = logging.getLogger(__name__)


def check_red_flags_rule_based(
    symptoms: List[str],
    user_input: str
) -> Tuple[List[str], bool]:
    """
    Rule-based red flag detection using predefined patterns.
    
    Args:
        symptoms: Extracted symptom list
        user_input: Original user input
    
    Returns:
        Tuple of (red_flags_found, is_emergency)
    """
    red_flags = []
    text_lower = user_input.lower()
    
    # Check each category of critical red flags
    for category, patterns in CRITICAL_RED_FLAGS.items():
        for pattern in patterns:
            # Check in both extracted symptoms and original text
            if pattern in text_lower or any(pattern in symptom.lower() for symptom in symptoms):
                red_flag_entry = f"{category.upper()}: {pattern}"
                if red_flag_entry not in red_flags:
                    red_flags.append(red_flag_entry)
    
    # Additional severity-based checks
    severity_keywords = ["severe", "sudden", "worst", "crushing", "unbearable", "can't breathe"]
    high_severity_present = any(keyword in text_lower for keyword in severity_keywords)
    
    # Emergency if red flags present AND high severity
    is_emergency = len(red_flags) > 0 and high_severity_present
    
    # Also emergency if specific critical combinations
    critical_combinations = [
        ["chest pain", "arm"],
        ["headache", "vision"],
        ["difficulty breathing", "swelling"],
        ["unconscious"],
        ["seizure"],
        ["severe bleeding"],
    ]
    
    for combo in critical_combinations:
        if all(any(term in text_lower for term in [c]) for c in combo):
            is_emergency = True
            break
    
    return red_flags, is_emergency


def check_red_flags_llm(
    symptoms: List[str],
    user_input: str,
    llm_chain: MedicalLLMChain
) -> Tuple[List[str], bool]:
    """
    LLM-based red flag detection for nuanced cases.
    
    Args:
        symptoms: Extracted symptom list
        user_input: Original user input
        llm_chain: LLM chain for analysis
    
    Returns:
        Tuple of (additional_red_flags, is_emergency)
    """
    try:
        prompt = f"""Analyze these symptoms for medical emergency indicators:

Symptoms: {', '.join(symptoms)}
Full description: "{user_input}"

Identify ANY potential medical emergency red flags. Consider:
- Cardiac events (chest pain, arm pain, shortness of breath)
- Stroke signs (sudden weakness, speech problems, vision changes)
- Severe allergic reactions
- Respiratory distress
- Severe bleeding or trauma
- Neurological emergencies

Respond in this format:
RED FLAGS: [list any found, or "none"]
EMERGENCY: [yes/no]
REASONING: [brief explanation]

Analysis:"""
        
        response = llm_chain.invoke_with_safety(
            prompt=prompt,
            system_context="You are a medical emergency triage assistant. Be conservative - when in doubt, flag as potential emergency."
        )
        
        # Parse response
        response_lower = response.lower()
        
        # Extract red flags
        additional_flags = []
        if "red flags:" in response_lower:
            flags_section = response.split("RED FLAGS:")[-1].split("EMERGENCY:")[0]
            if "none" not in flags_section.lower():
                additional_flags = [f.strip() for f in flags_section.split(",") if f.strip()]
        
        # Check emergency status
        is_emergency = "emergency: yes" in response_lower or "emergency:yes" in response_lower
        
        return additional_flags, is_emergency
        
    except Exception as e:
        logger.error(f"LLM red flag detection failed: {e}")
        # Fail-safe: don't add flags but don't suppress existing ones
        return [], False


def red_flag_detection_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Detect medical emergency red flags.
    
    This is a SAFETY-CRITICAL node. It can trigger emergency response.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with red flag analysis
    """
    logger.info("=== Red Flag Detection Node ===")
    
    symptoms = state.get("extracted_symptoms", [])
    user_input = state.get("user_input", "")
    severity = state.get("severity_level", "unknown")
    
    if not symptoms and not user_input:
        logger.warning("No symptoms or input to analyze")
        return {
            "red_flags": [],
            "is_emergency": False,
            "reasoning_trace": state.get("reasoning_trace", []) + ["No symptoms to analyze for red flags"],
            "node_execution_order": state.get("node_execution_order", []) + ["red_flag_detection"]
        }
    
    # Rule-based detection (fast, deterministic)
    rule_based_flags, rule_based_emergency = check_red_flags_rule_based(symptoms, user_input)
    
    # LLM-based detection (nuanced, context-aware)
    llm_chain = MedicalLLMChain()
    llm_flags, llm_emergency = check_red_flags_llm(symptoms, user_input, llm_chain)
    
    # Combine results (conservative approach - any flag counts)
    all_red_flags = list(set(rule_based_flags + llm_flags))
    is_emergency = rule_based_emergency or llm_emergency
    
    # Additional check: severe symptoms with red flags = emergency
    if severity == "severe" and len(all_red_flags) > 0:
        is_emergency = True
    
    # Build reasoning trace
    if all_red_flags:
        reasoning = f"⚠️ DETECTED {len(all_red_flags)} RED FLAG(S): {', '.join(all_red_flags[:3])}"
        if is_emergency:
            reasoning += " | 🚨 CLASSIFIED AS MEDICAL EMERGENCY"
    else:
        reasoning = "No red flags detected. Proceeding with standard assessment."
    
    logger.info(f"Red flags: {all_red_flags}")
    logger.info(f"Emergency status: {is_emergency}")
    
    return {
        "red_flags": all_red_flags,
        "is_emergency": is_emergency,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["red_flag_detection"],
    }
