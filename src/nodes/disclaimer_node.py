"""
Disclaimer Node
===============

ALWAYS executes. Adds medical disclaimer to every response.
This is legally and ethically critical.
"""

import logging
from typing import Dict, Any
from datetime import datetime

from src.state import MedicalState
from src.config import Config

logger = logging.getLogger(__name__)


def disclaimer_node(state: MedicalState) -> Dict[str, Any]:
    """
    LangGraph Node: Add medical disclaimer.
    
    This node ALWAYS executes to ensure legal and ethical compliance.
    
    Args:
        state: Current medical state
    
    Returns:
        Updated state with disclaimer
    """
    logger.info("=== Disclaimer Node ===")
    
    disclaimer = Config.MEDICAL_DISCLAIMER
    
    # Add timestamp to disclaimer
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    disclaimer_with_meta = f"{disclaimer}\n\n_Generated: {timestamp}_"
    
    reasoning = "Medical disclaimer added. Legal and ethical requirements satisfied."
    
    logger.info("Medical disclaimer added")
    
    return {
        "disclaimer": disclaimer_with_meta,
        "reasoning_trace": state.get("reasoning_trace", []) + [reasoning],
        "node_execution_order": state.get("node_execution_order", []) + ["disclaimer"],
    }
