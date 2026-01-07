# MediMind AI - Intelligent Medical Decision Support System

A sophisticated clinical reasoning assistant powered by LangGraph and local LLMs, designed to provide evidence-based medical insights while maintaining complete transparency in its decision-making process.

## Overview

MediMind AI is an advanced medical decision support system that combines the power of large language models with structured clinical reasoning workflows. Unlike traditional chatbot-based health assistants, this system employs a graph-based reasoning architecture that mirrors the systematic approach used by medical professionals.

The system analyzes patient symptoms through a multi-stage clinical reasoning pipeline, providing probabilistic condition hypotheses with detailed explanations, confidence scores, and actionable recommendations - all while being completely transparent about its reasoning process.

## What Makes This Different

Traditional AI health assistants typically provide direct answers without showing their reasoning. MediMind AI takes a fundamentally different approach:

**Explainable Clinical Reasoning**
Every recommendation comes with a complete reasoning trace showing exactly how the system arrived at its conclusions. You can see which symptoms were considered, which red flags were evaluated, and how confidence scores were calculated.

**Graph-Based Workflow Architecture**
Instead of a single LLM call, the system uses LangGraph to orchestrate a multi-node reasoning workflow. Each node performs a specific clinical reasoning task - symptom extraction, red flag detection, hypothesis generation, confidence calibration - ensuring systematic and thorough analysis.

**Privacy-First Design**
Runs entirely on local infrastructure using Ollama. Your medical information never leaves your machine, providing complete privacy and HIPAA-ready architecture.

**Confidence Calibration**
Unlike systems that present results with false certainty, MediMind AI applies sophisticated confidence calibration based on information completeness, symptom specificity, and diagnostic uncertainty. Low confidence scores prompt follow-up questions rather than premature conclusions.

**Interactive Clarification**
When information is insufficient, the system engages in intelligent conversation to gather necessary details. It asks targeted medical questions rather than accepting vague symptom descriptions.

**Educational Focus**
Designed as a decision support tool, not a replacement for medical professionals. Every interaction includes appropriate disclaimers and emphasizes the importance of professional medical evaluation.

## Architecture

The system employs a directed acyclic graph (DAG) architecture with seven specialized nodes:

**Symptom Extraction Node**
Parses natural language input to extract symptoms, duration, and severity. Normalizes terminology and handles various symptom descriptions.

**Red Flag Detection Node**
Identifies emergency indicators requiring immediate medical attention. Evaluates symptoms against known danger patterns.

**Follow-Up Generator Node**
Determines if additional information is needed and generates contextually relevant medical questions to gather missing details.

**Condition Hypothesis Node**
Generates probabilistic hypotheses about possible medical conditions. Provides reasoning for each hypothesis along with supporting symptoms.

**Confidence Calibration Node**
Applies mathematical calibration to confidence scores based on information completeness, symptom overlap, and diagnostic uncertainty.

**Recommendation Engine Node**
Generates appropriate next-step recommendations categorized by urgency level: emergency care, urgent care, routine consultation, or self-monitoring.

**Disclaimer Node**
Ensures all outputs include appropriate medical disclaimers and references to professional healthcare resources.

## Technology Stack

**LangGraph**: Orchestrates the multi-stage clinical reasoning workflow with conditional branching and state management.

**Ollama**: Provides local LLM inference with support for various models including Llama 2, Llama 3, and others.

**Streamlit**: Powers the interactive web interface with real-time conversation and results visualization.

**Python 3.10+**: Core implementation language with type hints and modern Python features.

**LangChain**: Handles LLM interactions, prompt management, and safety guardrails.

## Installation and Setup

Clone the repository and navigate to the project directory:

```
git clone <repository-url>
cd LangGraph_Medical_Copilot
```

Create and activate a Python virtual environment:

```
python -m venv venv
venv\Scripts\activate
```

Install required dependencies:

```
pip install -r requirements.txt
```

Install and start Ollama, then pull the required model:

```
ollama pull llama2:latest
```

Configure environment variables by creating a .env file:

```
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2:latest
```

## Running the Application

Start the Streamlit web interface:

```
streamlit run app.py
```

The application will open in your browser at http://localhost:8501

Alternatively, use the command-line interface:

```
python -m src.main
```

## Usage Examples

**Basic Symptom Analysis**

Input: "I have a severe headache and sensitivity to light for the past 6 hours"

The system will:
- Extract symptoms: headache (severe), photophobia
- Detect duration: 6 hours
- Check for red flags
- Generate condition hypotheses with confidence scores
- Provide urgency-appropriate recommendations

**Interactive Clarification**

Input: "I have fever"

The system recognizes insufficient information and asks:
- "How long have you had the fever?"
- "How would you rate the severity - mild, moderate, or severe?"

After receiving answers, it proceeds with comprehensive analysis.

**Emergency Detection**

Input: "Sudden crushing chest pain radiating to left arm"

The system:
- Immediately flags as potential emergency
- Bypasses normal workflow to priority recommendation
- Advises immediate emergency medical attention

## Clinical Safety Features

**Multi-Layer Safety Checks**
LLM responses are validated for appropriateness before presentation. Outputs that suggest self-diagnosis or treatment are rejected.

**Automatic Disclaimer Injection**
Every session includes clear disclaimers about the system being decision support only, not a diagnostic tool or replacement for professional medical care.

**Emergency Prioritization**
Red flag symptoms trigger immediate routing to emergency recommendations, bypassing normal hypothesis generation.

**Confidence Transparency**
Low confidence scores are clearly displayed, and the system explicitly states when professional evaluation is needed due to uncertainty.

## Configuration

The system can be configured through environment variables and the src/config.py file:

**Model Selection**: Choose between different Ollama models based on your hardware capabilities and accuracy requirements.

**Follow-Up Limits**: Configure maximum number of clarification questions before proceeding with analysis.

**Confidence Thresholds**: Adjust thresholds for triggering different recommendation urgency levels.

**Log Levels**: Control verbosity of diagnostic logging for debugging and monitoring.

## Development and Testing

Run the test suite:

```
pytest tests/
```

View example cases:

```
python examples/example_cases.py
```

Examine the reasoning graph structure:

```
python -c "from src.graph import get_graph_visualization; print(get_graph_visualization())"
```

## Medical Disclaimer

This system provides decision support for educational and informational purposes only. It does not diagnose medical conditions, prescribe treatments, or replace professional medical advice from qualified healthcare practitioners.

Always consult registered medical practitioners licensed by appropriate medical councils before making any health decisions. In case of medical emergency, seek immediate professional help.

This tool is not approved as a medical device and is not affiliated with any government health authority or medical institution.

## Contributing

Contributions are welcome. Please ensure all code follows the existing architecture patterns, includes appropriate type hints, and passes the test suite.

## License

This project is provided as-is for educational and research purposes. Consult legal counsel before using in any clinical or commercial setting.

## Future Enhancements

Planned improvements include:

Integration with medical knowledge bases for enhanced hypothesis generation.

Multi-modal input support for symptom photographs and vital sign data.

Personalized follow-up tracking and symptom progression monitoring.

Healthcare provider dashboard for reviewing system interactions and recommendations.

Enhanced calibration using real-world diagnostic accuracy data.

Support for multiple languages beyond English.
