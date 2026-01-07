"""
Test Cases for Medical Reasoning Graph
=======================================

Integration tests for the complete graph workflow.
"""

import pytest
from src.graph import run_medical_reasoning, initialize_state
from src.state import RecommendationType, SeverityLevel


class TestGraphExecution:
    """Tests for complete graph execution."""
    
    @pytest.mark.skipif(True, reason="Requires Ollama running - manual test")
    def test_simple_workflow(self):
        """Test simple symptom workflow."""
        user_input = "I have a mild headache for 2 days"
        
        result = run_medical_reasoning(user_input)
        
        # Should complete without errors
        assert result is not None
        
        # Should have executed nodes
        assert len(result["node_execution_order"]) > 0
        
        # Should have disclaimer
        assert len(result["disclaimer"]) > 0
        
        # Should not be emergency
        assert result["is_emergency"] == False
    
    @pytest.mark.skipif(True, reason="Requires Ollama running - manual test")
    def test_emergency_workflow(self):
        """Test emergency detection workflow."""
        user_input = "sudden severe chest pain radiating to left arm"
        
        result = run_medical_reasoning(user_input)
        
        # Should detect emergency
        assert result["is_emergency"] == True or len(result["red_flags"]) > 0
        
        # Should recommend emergency action
        assert result["recommendation_type"] == RecommendationType.EMERGENCY
        
        # Should have disclaimer
        assert len(result["disclaimer"]) > 0


class TestStateInitialization:
    """Tests for state initialization."""
    
    def test_initialize_empty_state(self):
        """Test initialization of empty state."""
        state = initialize_state("test input")
        
        assert state["user_input"] == "test input"
        assert state["extracted_symptoms"] == []
        assert state["severity_level"] == SeverityLevel.UNKNOWN
        assert state["is_emergency"] == False
        assert state["confidence_score"] == 0.0
    
    def test_initialize_with_history(self):
        """Test initialization with conversation history."""
        history = [
            {"role": "user", "content": "previous message", "timestamp": "2024-01-01"}
        ]
        
        state = initialize_state("new input", history)
        
        assert state["user_input"] == "new input"
        assert len(state["conversation_history"]) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
