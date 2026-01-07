"""
Symptom Extraction Node
========================

Extracts symptoms, duration, and severity from user input.
Normalizes to medical terminology for consistent reasoning.
"""

import logging
import re
from datetime import datetime
from typing import Dict, Any, List

from src.state import MedicalState, SeverityLevel, SYMPTOM_ALIASES
from src.llm import MedicalLLMChain

logger = logging.getLogger(__name__)


def normalize_symptoms(raw_symptoms: List[str]) -> List[str]:
    """
    Normalize symptom descriptions to standard medical terms.
    
    Args:
        raw_symptoms: List of symptom descriptions from user
    
    Returns:
        Normalized symptom list
    """
    normalized = []
    
    for symptom in raw_symptoms:
        symptom_lower = symptom.lower().strip()
        
        # Check if symptom matches any aliases
        matched = False
        for standard_term, aliases in SYMPTOM_ALIASES.items():
            if symptom_lower in aliases or symptom_lower == standard_term:
                if standard_term not in normalized:
                    normalized.append(standard_term)
                matched = True
                break
        
        # If no match found, keep original (cleaned)
        if not matched and symptom_lower not in normalized:
            normalized.append(symptom_lower)
    
    return normalized


def extract_duration(text: str) -> str:
    """
    Extract temporal information from text.
    
    Args:
        text: User input text
    
    Returns:
        Duration string or "unknown"
    """
    text_lower = text.lower()
    
    # Common duration patterns
    patterns = [
        (r'(\d+)\s*(day|days)', lambda m: f"{m.group(1)} day(s)"),
        (r'(\d+)\s*(week|weeks)', lambda m: f"{m.group(1)} week(s)"),
        (r'(\d+)\s*(month|months)', lambda m: f"{m.group(1)} month(s)"),
        (r'(\d+)\s*(hour|hours)', lambda m: f"{m.group(1)} hour(s)"),
        (r'(today|this morning|tonight)', lambda m: "less than 1 day"),
        (r'(yesterday)', lambda m: "1 day"),
        (r'(last night)', lambda m: "1 day"),
        (r'(few days)', lambda m: "2-3 days"),
        (r'(several days)', lambda m: "3-5 days"),
        (r'(a while|some time)', lambda m: "several days"),
    ]
    
    for pattern, formatter in patterns:
        match = re.search(pattern, text_lower)
        if match:
            return formatter(match)
    
    return "unknown"


def extract_severity(text: str, llm_chain: MedicalLLMChain) -> SeverityLevel:
    """
    Determine severity level from user description.
    
    Args:
        text: User input text
        llm_chain: LLM chain for analysis
    
    Returns:
        SeverityLevel enum value
    """
    text_lower = text.lower()
    
    # Rule-based severity indicators
    critical_indicators = ["severe", "worst", "unbearable", "excruciating", "can't", "unable"]
    moderate_indicators = ["moderate", "significant", "quite", "very", "bad"]
    mild_indicators = ["mild", "slight", "minor", "little", "a bit"]
    
    # Count indicators
    critical_count = sum(1 for word in critical_indicators if word in text_lower)
    moderate_count = sum(1 for word in moderate_indicators if word in text_lower)
    mild_count = sum(1 for word in mild_indicators if word in text_lower)
    
    if critical_count > 0:
        return SeverityLevel.SEVERE
    elif moderate_count > 0:
        return SeverityLevel.MODERATE
    elif mild_count > 0:
        return SeverityLevel.MILD
    
    # Use LLM for ambiguous cases
    try:
        prompt = f"""Analyze the severity level of these symptoms:

"{text}"

Respond with ONLY ONE WORD from: mild, moderate, severe, critical, unknown

Severity:"""
        
        response = llm_chain.invoke_with_safety(
            prompt=prompt,
            system_context="You are analyzing medical symptom severity."
        )
        
        severity_text = response.strip().lower()
        
        # Map response to enum
        severity_map = {
            "mild": SeverityLevel.MILD,
            "moderate": SeverityLevel.MODERATE,
            "severe": SeverityLevel.SEVERE,
            "critical": SeverityLevel.CRITICAL,
        }
        
        return severity_map.get(severity_text, SeverityLevel.UNKNOWN)
        
    except Exception as e:
        logger.warning(f"LLM severity extraction failed: {e}")
        return SeverityLevel.UNKNOWN


def symptom_extraction_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Extract symptoms from user input.
    
    This is a PURE function that takes state and returns updated state.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with extracted symptoms
    """
    logger.info("=== Symptom Extraction Node ===")
    
    user_input = state.get("user_input", "")
    
    if not user_input:
        logger.warning("Empty user input")
        return {
            "extracted_symptoms": [],
            "symptom_duration": "unknown",
            "severity_level": SeverityLevel.UNKNOWN,
            "reasoning_trace": ["No user input provided"],
            "node_execution_order": state.get("node_execution_order", []) + ["symptom_extraction"]
        }
    
    # Initialize LLM chain
    llm_chain = MedicalLLMChain()
    
    # Extract symptoms using LLM
    extraction_prompt = f"""Extract ALL symptoms mentioned in this text. 

Text: "{user_input}"

List each symptom on a new line. Be specific but concise.
If no symptoms are mentioned, respond with "No symptoms mentioned".

Symptoms:"""
    
    try:
        response = llm_chain.invoke_with_safety(
            prompt=extraction_prompt,
            system_context="Extract medical symptoms from user text. List each symptom clearly."
        )
        
        # Parse symptoms
        raw_symptoms = [
            line.strip().lstrip("-•*").strip()
            for line in response.split("\n")
            if line.strip() and "no symptoms" not in line.lower()
        ]
        
        # Normalize symptoms
        normalized_symptoms = normalize_symptoms(raw_symptoms)
        
    except Exception as e:
        logger.error(f"Symptom extraction failed: {e}")
        normalized_symptoms = []
    
    # Extract duration
    duration = extract_duration(user_input)
    
    # Extract severity
    severity = extract_severity(user_input, llm_chain)
    
    # Extract patient context (age, gender if mentioned)
    patient_context = {}
    if any(word in user_input.lower() for word in ["child", "baby", "infant", "toddler"]):
        patient_context["age_group"] = "pediatric"
    elif any(word in user_input.lower() for word in ["elderly", "senior", "old"]):
        patient_context["age_group"] = "elderly"
    else:
        patient_context["age_group"] = "adult"
    
    # Build reasoning trace
    reasoning = f"Extracted {len(normalized_symptoms)} symptom(s): {', '.join(normalized_symptoms)}. "
    reasoning += f"Duration: {duration}. Severity: {severity.value}."
    
    logger.info(f"Extracted symptoms: {normalized_symptoms}")
    logger.info(f"Duration: {duration}, Severity: {severity.value}")
    
    return {
        "extracted_symptoms": normalized_symptoms,
        "symptom_duration": duration,
        "severity_level": severity,
        "patient_context": patient_context,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["symptom_extraction"],
        "timestamp": datetime.now().isoformat(),
    }
