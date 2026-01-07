"""
LLM Initialization and Utilities
=================================

Handles LLM setup with Ollama for local, privacy-preserving inference.
"""

from langchain_ollama import ChatOllama
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from src.config import Config
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def get_llm(
    model: Optional[str] = None,
    temperature: float = 0.3,
    **kwargs
) -> BaseChatModel:
    """
    Initialize and return LLM instance.
    
    Args:
        model: Model name (defaults to Config.OLLAMA_MODEL)
        temperature: Sampling temperature (0.0-1.0)
            - Lower = more deterministic
            - Higher = more creative
            For medical use, we keep it low for consistency
        **kwargs: Additional parameters for ChatOllama
    
    Returns:
        Configured LLM instance
    """
    model_name = model or Config.OLLAMA_MODEL
    
    logger.info(f"Initializing LLM: {model_name} at {Config.OLLAMA_BASE_URL}")
    
    try:
        llm = ChatOllama(
            base_url=Config.OLLAMA_BASE_URL,
            model=model_name,
            temperature=temperature,
            **kwargs
        )
        
        # Test the connection
        logger.info("Testing LLM connection...")
        test_response = llm.invoke("Say 'OK' if you're working")
        logger.info(f"LLM test successful: {test_response.content[:50]}")
        
        return llm
        
    except Exception as e:
        logger.error(f"Failed to initialize LLM: {e}")
        raise RuntimeError(
            f"Could not connect to Ollama at {Config.OLLAMA_BASE_URL}. "
            f"Make sure Ollama is running and model '{model_name}' is pulled. "
            f"Run: ollama pull {model_name}"
        ) from e


def create_medical_prompt(system_context: str, user_context: str) -> ChatPromptTemplate:
    """
    Create a medical-focused prompt template with safety constraints.
    
    Args:
        system_context: System-level instructions
        user_context: User query context
    
    Returns:
        ChatPromptTemplate configured for medical reasoning
    """
    template = ChatPromptTemplate.from_messages([
        ("system", """You are a medical reasoning assistant that helps extract and analyze symptoms.

CRITICAL CONSTRAINTS:
- You do NOT diagnose medical conditions
- You do NOT prescribe treatments or medications
- You do NOT provide definitive medical answers
- You ONLY assist with symptom extraction and hypothesis generation
- You MUST flag potential medical emergencies
- You MUST be cautious and conservative in your assessments

{system_context}

Always think step-by-step and provide reasoning for your analysis."""),
        ("user", "{user_context}")
    ])
    
    return template


class MedicalLLMChain:
    """
    Wrapper for LLM chains with medical-specific constraints.
    """
    
    def __init__(self, llm: Optional[BaseChatModel] = None):
        self.llm = llm or get_llm()
    
    def invoke_with_safety(
        self,
        prompt: str,
        system_context: str = "",
        **kwargs
    ) -> str:
        """
        Invoke LLM with safety constraints.
        
        Args:
            prompt: User prompt
            system_context: Additional system context
            **kwargs: Additional parameters
        
        Returns:
            LLM response text
        """
        template = create_medical_prompt(system_context, prompt)
        chain = template | self.llm
        
        try:
            response = chain.invoke({
                "system_context": system_context,
                "user_context": prompt
            })
            return response.content
        except Exception as e:
            logger.error(f"LLM invocation failed: {e}")
            raise
    
    def structured_extract(
        self,
        text: str,
        extraction_schema: str,
        **kwargs
    ) -> str:
        """
        Extract structured information from text.
        
        Args:
            text: Input text
            extraction_schema: Schema/format for extraction
            **kwargs: Additional parameters
        
        Returns:
            Extracted structured data
        """
        prompt = f"""Extract information from the following text according to this schema:

Schema: {extraction_schema}

Text: {text}

Provide your response in the exact format requested."""
        
        return self.invoke_with_safety(
            prompt=text,
            system_context=extraction_schema,
            **kwargs
        )
