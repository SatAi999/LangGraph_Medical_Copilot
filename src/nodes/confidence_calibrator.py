"""
Confidence Calibration Node
============================

Adjusts confidence scores based on multiple factors:
- Symptom specificity
- Information completeness
- Overlapping conditions
- Uncertainty penalties
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

from src.state import MedicalState, ConditionHypothesis, SeverityLevel

logger = logging.getLogger(__name__)


def calculate_information_completeness_penalty(
    symptoms: List[str],
    duration: str,
    severity: SeverityLevel
) -> float:
    """
    Calculate penalty for missing information.
    
    Args:
        symptoms: Extracted symptoms
        duration: Symptom duration
        severity: Severity level
    
    Returns:
        Penalty factor (0.0 to 1.0, where 1.0 = no penalty)
    """
    penalties = []
    
    # Symptom count penalty
    if len(symptoms) == 0:
        penalties.append(0.0)
    elif len(symptoms) == 1:
        penalties.append(0.7)
    elif len(symptoms) == 2:
        penalties.append(0.85)
    else:
        penalties.append(1.0)
    
    # Duration penalty
    if duration == "unknown":
        penalties.append(0.8)
    else:
        penalties.append(1.0)
    
    # Severity penalty
    if severity == SeverityLevel.UNKNOWN:
        penalties.append(0.85)
    else:
        penalties.append(1.0)
    
    # Return average penalty
    return sum(penalties) / len(penalties) if penalties else 0.5


def calculate_overlap_penalty(hypotheses: List[ConditionHypothesis]) -> float:
    """
    Penalize confidence when multiple conditions have similar confidence.
    
    This represents diagnostic uncertainty when symptoms are non-specific.
    
    Args:
        hypotheses: List of condition hypotheses
    
    Returns:
        Penalty factor (0.0 to 1.0)
    """
    if len(hypotheses) <= 1:
        return 1.0  # No penalty if only one hypothesis
    
    # Get top confidences
    confidences = [h["confidence"] for h in hypotheses]
    top_confidence = max(confidences) if confidences else 0.0
    
    # Count how many hypotheses are close to top confidence (within 0.15)
    close_competitors = sum(1 for c in confidences if c >= top_confidence - 0.15)
    
    # More competitors = lower confidence (more uncertainty)
    if close_competitors >= 3:
        return 0.7  # High uncertainty
    elif close_competitors == 2:
        return 0.85  # Moderate uncertainty
    else:
        return 1.0  # Clear leading hypothesis


def calculate_symptom_specificity_bonus(
    symptoms: List[str],
    hypotheses: List[ConditionHypothesis]
) -> float:
    """
    Bonus for specific/characteristic symptoms.
    
    Args:
        symptoms: Extracted symptoms
        hypotheses: Condition hypotheses
    
    Returns:
        Bonus factor (1.0 to 1.2)
    """
    # Specific symptoms that strongly indicate particular conditions
    specific_symptoms = {
        "chest pain radiating to arm": 1.15,
        "facial drooping": 1.2,
        "slurred speech": 1.15,
        "rash with fever": 1.1,
        "severe headache with vision changes": 1.15,
    }
    
    max_bonus = 1.0
    
    for symptom in symptoms:
        symptom_lower = symptom.lower()
        for specific, bonus in specific_symptoms.items():
            if specific in symptom_lower:
                max_bonus = max(max_bonus, bonus)
    
    return max_bonus


def calibrate_confidence(
    base_confidence: float,
    completeness_penalty: float,
    overlap_penalty: float,
    specificity_bonus: float
) -> float:
    """
    Apply all calibration factors to base confidence.
    
    Args:
        base_confidence: Original confidence from hypothesis
        completeness_penalty: Information completeness factor
        overlap_penalty: Condition overlap factor
        specificity_bonus: Symptom specificity factor
    
    Returns:
        Calibrated confidence (0.0 to 1.0)
    """
    # Apply penalties (multiplicative)
    calibrated = base_confidence * completeness_penalty * overlap_penalty
    
    # Apply bonus (additive, capped)
    if specificity_bonus > 1.0:
        calibrated = calibrated * specificity_bonus
    
    # Ensure bounds
    return min(max(calibrated, 0.0), 1.0)


def confidence_calibration_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Calibrate confidence scores.
    
    Adjusts confidence based on:
    - Information completeness
    - Symptom overlap between conditions
    - Symptom specificity
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with calibrated confidence
    """
    logger.info("=== Confidence Calibration Node ===")
    
    symptoms = state.get("extracted_symptoms", [])
    duration = state.get("symptom_duration", "unknown")
    severity = state.get("severity_level", SeverityLevel.UNKNOWN)
    hypotheses = state.get("possible_conditions", [])
    
    if not hypotheses:
        logger.warning("No hypotheses to calibrate")
        return {
            "confidence_score": 0.0,
            "reasoning_trace": state.get("reasoning_trace", []) + ["No hypotheses available for confidence calibration"],
            "node_execution_order": state.get("node_execution_order", []) + ["confidence_calibration"]
        }
    
    # Calculate calibration factors
    completeness_penalty = calculate_information_completeness_penalty(symptoms, duration, severity)
    overlap_penalty = calculate_overlap_penalty(hypotheses)
    specificity_bonus = calculate_symptom_specificity_bonus(symptoms, hypotheses)
    
    # Calibrate each hypothesis
    calibrated_hypotheses = []
    for hyp in hypotheses:
        original_confidence = hyp["confidence"]
        calibrated = calibrate_confidence(
            original_confidence,
            completeness_penalty,
            overlap_penalty,
            specificity_bonus
        )
        
        # Create updated hypothesis
        calibrated_hyp = dict(hyp)
        calibrated_hyp["confidence"] = calibrated
        calibrated_hypotheses.append(calibrated_hyp)
    
    # Overall confidence is the top hypothesis confidence
    overall_confidence = max(h["confidence"] for h in calibrated_hypotheses)
    
    # Build reasoning trace
    reasoning = f"Confidence calibration applied. "
    reasoning += f"Factors: Completeness={completeness_penalty:.2f}, "
    reasoning += f"Overlap={overlap_penalty:.2f}, "
    reasoning += f"Specificity={specificity_bonus:.2f}. "
    reasoning += f"Overall confidence: {overall_confidence:.2f}"
    
    logger.info(f"Calibration factors - Completeness: {completeness_penalty:.2f}, "
                f"Overlap: {overlap_penalty:.2f}, Specificity: {specificity_bonus:.2f}")
    logger.info(f"Overall confidence: {overall_confidence:.2f}")
    
    return {
        "possible_conditions": calibrated_hypotheses,
        "confidence_score": overall_confidence,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["confidence_calibration"],
    }
