"""
Configuration Management for Clinical Decision Co-Pilot
========================================================

Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# Load environment variables
load_dotenv()


class Config:
    """Central configuration class"""
    
    # ========== LLM Configuration ==========
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    
    # ========== Application Settings ==========
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENABLE_TRACE: bool = os.getenv("ENABLE_TRACE", "true").lower() == "true"
    
    # ========== Safety Settings ==========
    # Minimum confidence threshold for making recommendations
    MIN_CONFIDENCE_THRESHOLD: float = 0.3
    
    # Emergency detection sensitivity (lower = more sensitive)
    EMERGENCY_SENSITIVITY: float = 0.7
    
    # Maximum follow-up questions before forcing a recommendation
    MAX_FOLLOWUP_QUESTIONS: int = 3
    
    # ========== Prompts ==========
    MEDICAL_DISCLAIMER: str = """
⚠️ चिकित्सा अस्वीकरण / MEDICAL DISCLAIMER ⚠️

This AI system provides DECISION SUPPORT ONLY and does NOT:
• Diagnose medical conditions
• Prescribe treatments or medications
• Replace professional medical advice from qualified practitioners
• Guarantee accuracy or completeness of suggestions

ALWAYS consult qualified healthcare professionals registered with:
• National Medical Commission (NMC)
• State Medical Councils
• Indian Medical Association (IMA)

For accurate diagnosis, treatment plans, and medication decisions.

🚨 IN CASE OF MEDICAL EMERGENCY:
• Call 112 (National Emergency Number)
• Call 108 (Ambulance Services)
• Visit nearest hospital emergency department IMMEDIATELY

This system is:
• NOT a medical device under Medical Devices Rules, 2017
• NOT affiliated with any government health authority
• For educational and informational purposes ONLY
• NOT a substitute for professional medical care

Always prioritize consultation with registered medical practitioners (MBBS/MD/Ayurveda/Homeopathy).
"""
    
    # ========== Paths ==========
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    LOGS_DIR: Path = PROJECT_ROOT / "logs"
    EXAMPLES_DIR: Path = PROJECT_ROOT / "examples"
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        cls.LOGS_DIR.mkdir(exist_ok=True)
        cls.EXAMPLES_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def validate_ollama_connection(cls) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            import requests
            response = requests.get(f"{cls.OLLAMA_BASE_URL}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False


# Initialize directories on import
Config.ensure_directories()
