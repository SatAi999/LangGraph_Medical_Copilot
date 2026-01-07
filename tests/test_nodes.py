"""
Test Cases for Medical Reasoning Nodes
=======================================

Unit tests for individual LangGraph nodes.
"""

import pytest
from src.state import MedicalState, SeverityLevel, ConditionHypothesis
from src.nodes import (
    symptom_extraction_node,
    red_flag_detection_node,
    followup_generator_node,
    confidence_calibration_node,
    disclaimer_node,
)


class TestSymptomExtraction:
    """Tests for symptom extraction node."""
    
    def test_simple_symptoms(self):
        """Test extraction of simple symptoms."""
        state: MedicalState = {
            "user_input": "I have a headache and fever",
            "conversation_history": [],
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
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
        }
        
        result = symptom_extraction_node(state)
        
        assert len(result["extracted_symptoms"]) > 0
        assert "symptom_extraction" in result["node_execution_order"]
    
    def test_duration_extraction(self):
        """Test duration extraction."""
        state: MedicalState = {
            "user_input": "I have had a headache for 3 days",
            "conversation_history": [],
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
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
        }
        
        result = symptom_extraction_node(state)
        
        assert result["symptom_duration"] != "unknown"
        assert "day" in result["symptom_duration"].lower()


class TestRedFlagDetection:
    """Tests for red flag detection node."""
    
    def test_chest_pain_detection(self):
        """Test detection of chest pain red flag."""
        state: MedicalState = {
            "user_input": "severe chest pain radiating to left arm",
            "extracted_symptoms": ["chest pain", "radiating pain"],
            "conversation_history": [],
            "symptom_duration": "1 hour",
            "severity_level": SeverityLevel.SEVERE,
            "patient_context": {},
            "red_flags": [],
            "is_emergency": False,
            "followup_questions": [],
            "possible_conditions": [],
            "confidence_score": 0.0,
            "reasoning_trace": [],
            "recommendation": "",
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
        }
        
        result = red_flag_detection_node(state)
        
        assert len(result["red_flags"]) > 0
        assert result["is_emergency"] == True
    
    def test_no_red_flags(self):
        """Test case with no red flags."""
        state: MedicalState = {
            "user_input": "mild headache",
            "extracted_symptoms": ["headache"],
            "conversation_history": [],
            "symptom_duration": "2 days",
            "severity_level": SeverityLevel.MILD,
            "patient_context": {},
            "red_flags": [],
            "is_emergency": False,
            "followup_questions": [],
            "possible_conditions": [],
            "confidence_score": 0.0,
            "reasoning_trace": [],
            "recommendation": "",
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
        }
        
        result = red_flag_detection_node(state)
        
        assert len(result["red_flags"]) == 0
        assert result["is_emergency"] == False


class TestConfidenceCalibration:
    """Tests for confidence calibration node."""
    
    def test_calibration_with_multiple_hypotheses(self):
        """Test calibration with overlapping conditions."""
        hypotheses = [
            {
                "condition_name": "Common Cold",
                "confidence": 0.8,
                "reasoning": "Matches symptoms",
                "supporting_symptoms": ["cough", "fever"],
                "typical_duration": "7-10 days"
            },
            {
                "condition_name": "Flu",
                "confidence": 0.75,
                "reasoning": "Also matches",
                "supporting_symptoms": ["cough", "fever"],
                "typical_duration": "7-14 days"
            }
        ]
        
        state: MedicalState = {
            "user_input": "cough and fever",
            "extracted_symptoms": ["cough", "fever"],
            "symptom_duration": "2 days",
            "severity_level": SeverityLevel.MODERATE,
            "patient_context": {},
            "red_flags": [],
            "is_emergency": False,
            "followup_questions": [],
            "possible_conditions": hypotheses,
            "confidence_score": 0.0,
            "reasoning_trace": [],
            "recommendation": "",
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
            "conversation_history": [],
        }
        
        result = confidence_calibration_node(state)
        
        # Confidence should be calibrated (adjusted)
        assert result["confidence_score"] > 0.0
        assert result["confidence_score"] <= 1.0
        
        # Should have calibrated hypotheses
        assert len(result["possible_conditions"]) > 0


class TestDisclaimerNode:
    """Tests for disclaimer node."""
    
    def test_disclaimer_always_added(self):
        """Test that disclaimer is always added."""
        state: MedicalState = {
            "user_input": "test",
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
            "recommendation_type": "monitor",
            "disclaimer": "",
            "node_execution_order": [],
            "timestamp": "",
            "requires_followup": False,
            "conversation_history": [],
        }
        
        result = disclaimer_node(state)
        
        assert len(result["disclaimer"]) > 0
        assert "MEDICAL DISCLAIMER" in result["disclaimer"]
        assert "disclaimer" in result["node_execution_order"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
