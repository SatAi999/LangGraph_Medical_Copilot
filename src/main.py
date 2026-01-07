"""
CLI Entry Point for Medical Decision Co-Pilot
==============================================

Command-line interface for the clinical reasoning system.
"""

import logging
import sys
from pathlib import Path
from colorama import init, Fore, Style
from datetime import datetime

# Initialize colorama for Windows color support
init(autoreset=True)

# Setup logging
from src.config import Config

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOGS_DIR / f'medical_copilot_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

from src.graph import run_medical_reasoning, get_graph_visualization
from src.state import RecommendationType


def print_banner():
    """Print application banner."""
    banner = f"""
{Fore.CYAN}{'=' * 70}
    🏥 LangGraph Clinical Decision Co-Pilot 🏥
{'=' * 70}{Style.RESET_ALL}

{Fore.YELLOW}MEDICAL DISCLAIMER: This is a decision support tool ONLY.
It does NOT diagnose, prescribe, or replace professional medical advice.
Always consult qualified healthcare professionals.{Style.RESET_ALL}

{Fore.GREEN}Type 'help' for commands, 'graph' to see workflow, 'quit' to exit.{Style.RESET_ALL}
{'=' * 70}
"""
    print(banner)


def print_help():
    """Print help information."""
    help_text = f"""
{Fore.CYAN}Available Commands:{Style.RESET_ALL}
  - {Fore.GREEN}help{Style.RESET_ALL}    : Show this help message
  - {Fore.GREEN}graph{Style.RESET_ALL}   : Display graph visualization
  - {Fore.GREEN}clear{Style.RESET_ALL}   : Clear conversation history
  - {Fore.GREEN}quit{Style.RESET_ALL}    : Exit the application

{Fore.CYAN}Usage:{Style.RESET_ALL}
  Simply describe your symptoms naturally. For example:
  "I have a headache and mild fever for 2 days"
  "Sudden chest pain radiating to my left arm"
"""
    print(help_text)


def format_output(state: dict):
    """
    Format and display the medical reasoning output.
    
    Args:
        state: Final medical state
    """
    print(f"\n{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}CLINICAL REASONING RESULTS{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")
    
    # Symptoms
    symptoms = state.get("extracted_symptoms", [])
    if symptoms:
        print(f"{Fore.GREEN}🧾 Observed Symptoms:{Style.RESET_ALL}")
        for symptom in symptoms:
            print(f"   • {symptom}")
        print()
    
    # Duration and Severity
    duration = state.get("symptom_duration", "unknown")
    severity = state.get("severity_level", "unknown")
    print(f"{Fore.GREEN}⏱️  Duration:{Style.RESET_ALL} {duration}")
    print(f"{Fore.GREEN}📊 Severity:{Style.RESET_ALL} {severity}")
    print()
    
    # Red Flags
    red_flags = state.get("red_flags", [])
    if red_flags:
        print(f"{Fore.RED}⚠️  RED FLAGS DETECTED:{Style.RESET_ALL}")
        for flag in red_flags:
            print(f"   {Fore.RED}🚨 {flag}{Style.RESET_ALL}")
        print()
    else:
        print(f"{Fore.GREEN}⚠️  Red Flags:{Style.RESET_ALL} None detected")
        print()
    
    # Follow-up Questions
    followup = state.get("followup_questions", [])
    if followup:
        print(f"{Fore.YELLOW}❓ Follow-Up Questions:{Style.RESET_ALL}")
        for i, question in enumerate(followup, 1):
            print(f"   {i}. {question}")
        print(f"\n{Fore.YELLOW}Please answer these questions for better assessment.{Style.RESET_ALL}\n")
        return  # Don't show full results yet if follow-up needed
    
    # Possible Conditions
    conditions = state.get("possible_conditions", [])
    if conditions:
        print(f"{Fore.GREEN}🧠 Possible Conditions (Hypotheses, NOT Diagnoses):{Style.RESET_ALL}")
        for i, cond in enumerate(conditions, 1):
            confidence_pct = int(cond['confidence'] * 100)
            print(f"   {i}. {cond['condition_name']}")
            print(f"      Confidence: {confidence_pct}%")
            print(f"      Reasoning: {cond['reasoning']}")
            print()
    
    # Overall Confidence
    confidence = state.get("confidence_score", 0.0)
    confidence_pct = int(confidence * 100)
    
    # Color code confidence
    if confidence >= 0.7:
        conf_color = Fore.GREEN
    elif confidence >= 0.4:
        conf_color = Fore.YELLOW
    else:
        conf_color = Fore.RED
    
    print(f"{Fore.GREEN}📊 Overall Confidence:{Style.RESET_ALL} {conf_color}{confidence_pct}%{Style.RESET_ALL}")
    print()
    
    # Recommendation
    rec_type = state.get("recommendation_type", RecommendationType.MONITOR)
    recommendation = state.get("recommendation", "")
    
    # Color code recommendation type
    if rec_type == RecommendationType.EMERGENCY:
        rec_color = Fore.RED
        rec_icon = "🚨"
    elif rec_type == RecommendationType.URGENT_CARE:
        rec_color = Fore.YELLOW
        rec_icon = "⚠️"
    else:
        rec_color = Fore.GREEN
        rec_icon = "🩺"
    
    print(f"{rec_color}{rec_icon} Recommended Next Step:{Style.RESET_ALL}")
    print(f"{recommendation}\n")
    
    # Disclaimer
    disclaimer = state.get("disclaimer", "")
    if disclaimer:
        print(f"{Fore.YELLOW}{disclaimer}{Style.RESET_ALL}\n")
    
    # Reasoning Trace (if trace enabled)
    if Config.ENABLE_TRACE:
        trace = state.get("reasoning_trace", [])
        nodes = state.get("node_execution_order", [])
        
        print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}REASONING TRACE (Explainability){Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")
        
        print(f"{Fore.GREEN}Nodes Executed:{Style.RESET_ALL} {' → '.join(nodes)}\n")
        
        print(f"{Fore.GREEN}Reasoning Steps:{Style.RESET_ALL}")
        for i, step in enumerate(trace, 1):
            print(f"  {i}. {step}")
        print()


def main():
    """Main CLI loop."""
    print_banner()
    
    # Check Ollama connection
    if not Config.validate_ollama_connection():
        print(f"{Fore.RED}❌ Cannot connect to Ollama at {Config.OLLAMA_BASE_URL}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Please ensure:{Style.RESET_ALL}")
        print(f"  1. Ollama is installed and running")
        print(f"  2. Model '{Config.OLLAMA_MODEL}' is pulled")
        print(f"  3. Run: ollama pull {Config.OLLAMA_MODEL}")
        sys.exit(1)
    
    print(f"{Fore.GREEN}✓ Connected to Ollama ({Config.OLLAMA_MODEL}){Style.RESET_ALL}\n")
    
    conversation_history = []
    
    while True:
        try:
            # Get user input
            user_input = input(f"{Fore.CYAN}You:{Style.RESET_ALL} ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print(f"\n{Fore.CYAN}Thank you for using Clinical Decision Co-Pilot. Stay healthy! 🏥{Style.RESET_ALL}\n")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'graph':
                print(get_graph_visualization())
                continue
            
            elif user_input.lower() == 'clear':
                conversation_history = []
                print(f"{Fore.GREEN}✓ Conversation history cleared.{Style.RESET_ALL}\n")
                continue
            
            # Run medical reasoning
            print(f"\n{Fore.YELLOW}⚙️  Analyzing symptoms...{Style.RESET_ALL}\n")
            
            state = run_medical_reasoning(user_input, conversation_history)
            
            # Update conversation history
            conversation_history.append({
                "role": "user",
                "content": user_input,
                "timestamp": datetime.now().isoformat()
            })
            
            # Display results
            format_output(state)
            
            # Add assistant response to history
            conversation_history.append({
                "role": "assistant",
                "content": state.get("recommendation", ""),
                "timestamp": datetime.now().isoformat()
            })
            
        except KeyboardInterrupt:
            print(f"\n\n{Fore.CYAN}Interrupted. Type 'quit' to exit.{Style.RESET_ALL}\n")
            continue
        
        except Exception as e:
            logger.error(f"Error during processing: {e}", exc_info=True)
            print(f"\n{Fore.RED}❌ An error occurred: {e}{Style.RESET_ALL}\n")
            print(f"{Fore.YELLOW}Please try again or type 'help' for assistance.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
