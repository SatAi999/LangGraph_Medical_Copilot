# 🏥 LangGraph Clinical Decision Co-Pilot

## Project Overview

A production-grade, stateful medical reasoning agent built with **LangGraph** that demonstrates:

- ✅ **Advanced LangGraph patterns** (conditional routing, state management)
- ✅ **Safety-critical AI** (red flag detection, confidence calibration)
- ✅ **Explainable AI** (complete reasoning traces, transparency)
- ✅ **Ethical AI constraints** (no diagnosis, no prescriptions)
- ✅ **Clean architecture** (testable nodes, pure functions)
- ✅ **Production patterns** (logging, error handling, documentation)

---

## 🎯 What This Project Demonstrates

### For Recruiters / Technical Reviewers

This project showcases:

1. **LangGraph Expertise**
   - Complex multi-node workflows
   - Conditional edge routing
   - Stateful agent architecture
   - Graph visualization

2. **LLM Engineering**
   - Prompt engineering with safety constraints
   - Local LLM integration (Ollama)
   - Temperature tuning for deterministic output
   - Structured information extraction

3. **Software Engineering**
   - Clean, documented code
   - Type safety (TypedDict, Enums)
   - Unit and integration tests
   - Modular architecture
   - Error handling

4. **AI Safety & Ethics**
   - Red flag detection for emergencies
   - Confidence calibration (uncertainty quantification)
   - Mandatory disclaimers
   - No hallucinated medical claims

5. **Domain Knowledge**
   - Medical symptom analysis
   - Emergency triage logic
   - Hypothesis generation
   - Risk stratification

### Technical Highlights

```python
# Stateful architecture with TypedDict
class MedicalState(TypedDict):
    user_input: str
    extracted_symptoms: list[str]
    red_flags: list[str]
    confidence_score: float
    reasoning_trace: list[str]
    # ... complete state tracking

# Pure, testable nodes
def symptom_extraction_node(state: MedicalState) -> Dict[str, Any]:
    """Extract symptoms from user input."""
    # Logic here...
    return {
        "extracted_symptoms": symptoms,
        "reasoning_trace": updated_trace
    }

# Conditional routing
workflow.add_conditional_edges(
    "red_flag_detection",
    route_after_red_flags,
    {
        "emergency": "emergency_response",
        "continue": "followup_generator"
    }
)
```

---

## 📊 Project Metrics

- **Lines of Code**: ~3,500+ (Python)
- **Nodes**: 7 specialized reasoning nodes
- **Test Cases**: 8 medical scenarios
- **Documentation**: 6 comprehensive guides
- **UI**: 2 interfaces (Streamlit + CLI)
- **Dependencies**: Well-managed, minimal

---

## 🏗️ Architecture

### Graph Workflow

```
User Input → Symptom Extraction → Red Flag Detection
                                          ↓
                              [Emergency?] ─YES→ Emergency Response
                                    ↓ NO              ↓
                            Follow-Up Questions       ↓
                                    ↓                 ↓
                            Condition Hypothesis      ↓
                                    ↓                 ↓
                            Confidence Calibration    ↓
                                    ↓                 ↓
                            Recommendation ←──────────┘
                                    ↓
                            Disclaimer (always)
                                    ↓
                                  Output
```

### Node Responsibilities

| Node | Input | Output | AI Method |
|------|-------|--------|-----------|
| **Symptom Extraction** | Raw text | Normalized symptoms, duration, severity | LLM + Rules |
| **Red Flag Detection** | Symptoms | Emergency indicators | Rules + LLM |
| **Follow-Up Generator** | Partial info | Clarifying questions | LLM |
| **Condition Hypothesis** | Symptoms | Possible conditions with reasoning | LLM |
| **Confidence Calibration** | Hypotheses | Calibrated confidence scores | Mathematical |
| **Recommendation** | All above | Safe next-step guidance | LLM + Rules |
| **Disclaimer** | None | Legal/ethical notice | Static |

---

## 🎓 Key Learnings Demonstrated

### 1. LangGraph Patterns

**Conditional Routing:**
```python
def route_after_red_flags(state: MedicalState) -> Literal["emergency", "followup"]:
    if state.get("is_emergency") or state.get("red_flags"):
        return "emergency"
    return "followup"
```

**State Evolution:**
- Each node returns partial state updates
- Graph merges updates into complete state
- Immutable state pattern (functional)

**Edge Types:**
- Direct edges (deterministic flow)
- Conditional edges (decision points)
- END (terminal state)

### 2. Safety Mechanisms

**Confidence Calibration:**
```python
calibrated_confidence = (
    base_confidence 
    × completeness_penalty    # Missing info → lower confidence
    × overlap_penalty         # Multiple possibilities → uncertainty
    × specificity_bonus       # Characteristic symptoms → higher confidence
)
```

**Emergency Detection:**
- Rule-based (fast, deterministic)
- LLM-based (nuanced, context-aware)
- Conservative union (any match = flag)

### 3. Explainability

Every decision tracked:
```json
{
  "node_execution_order": ["symptom_extraction", "red_flag_detection", ...],
  "reasoning_trace": [
    "Extracted 3 symptoms: headache, fever, cough",
    "No red flags detected",
    "Confidence calibration: 0.68 (adjusted for incomplete duration info)"
  ]
}
```

---

## 🛠️ Tech Stack

| Component | Technology | Reason |
|-----------|-----------|--------|
| **Agent Framework** | LangGraph | State-based workflows, conditional routing |
| **LLM Integration** | LangChain + Ollama | Local LLMs, privacy-preserving |
| **Type Safety** | TypedDict, Enums | Structured state, IDE support |
| **UI** | Streamlit | Rapid prototyping, interactive |
| **Testing** | Pytest | Unit and integration tests |
| **Documentation** | Markdown | Comprehensive guides |

---

## 📈 Results

### Example Output (Headache + Fever)

```
🧾 Observed Symptoms: headache, fever
⏱️  Duration: 2 days
📊 Severity: mild
⚠️  Red Flags: None

🧠 Possible Conditions:
1. Viral Upper Respiratory Infection (75% confidence)
   Reasoning: Headache and fever are typical of viral infections.
              Duration matches early-stage presentation.

📊 Overall Confidence: 68%
   (Calibrated for: symptom count=2, duration=known, severity=known)

🩺 Recommendation: Self-care measures with monitoring.
   Rest, hydration, OTC pain relievers if needed.
   Consult doctor if symptoms worsen or persist >7 days.
```

### Example Output (Chest Pain Emergency)

```
🚨 MEDICAL EMERGENCY DETECTED

🧾 Symptoms: severe chest pain, radiating to arm
⚠️  RED FLAGS:
   • CARDIAC: chest pain
   • CARDIAC: pain radiating to arm

🚨 IMMEDIATE ACTION REQUIRED:
   • Call emergency services (911) NOW
   • Do NOT drive yourself
   • Note time of symptom onset
```

---

## 🎯 Use Cases

### Educational
- Understanding clinical reasoning workflows
- Learning LangGraph patterns
- Studying AI safety implementations
- Exploring explainable AI

### Portfolio
- Demonstrating LLM engineering skills
- Showcasing software architecture
- Proving domain knowledge application
- Highlighting ethical AI development

### Research
- Confidence calibration methods
- Multi-agent reasoning patterns
- Emergency detection algorithms
- Human-AI interaction design

---

## 🚀 Quick Start

```bash
# 1. Setup (automated)
python setup.py

# 2. Activate environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Run Streamlit UI
streamlit run app.py

# 4. Or run CLI
python src/main.py

# 5. Or test with examples
python examples/example_cases.py --all
```

---

## 📚 Documentation

- **[README.md](README.md)** - Complete project overview
- **[QUICKSTART.md](QUICKSTART.md)** - Installation and first steps
- **[USAGE.md](USAGE.md)** - Detailed usage guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical deep-dive
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guidelines

---

## ⚠️ Important Disclaimers

### This is NOT:
- ❌ A medical device
- ❌ FDA approved
- ❌ A substitute for medical advice
- ❌ HIPAA compliant
- ❌ Production medical software

### This IS:
- ✅ Educational demonstration
- ✅ Portfolio project
- ✅ LangGraph showcase
- ✅ AI safety example
- ✅ Open-source learning tool

**Always consult qualified healthcare professionals for medical decisions.**

---

## 🎓 Skills Demonstrated

### AI/ML
- Large Language Model integration
- Prompt engineering
- Confidence calibration
- Multi-agent reasoning
- Explainable AI

### Software Engineering
- Clean architecture
- Type safety
- Unit testing
- Documentation
- Error handling
- Logging

### Domain Expertise
- Medical terminology
- Clinical reasoning workflows
- Emergency triage
- Risk assessment
- Ethical constraints

### Tools & Frameworks
- LangGraph
- LangChain
- Ollama
- Streamlit
- Pytest
- Git

---

## 🏆 Project Quality Indicators

- ✅ **Comprehensive documentation** (6 guides)
- ✅ **Production-grade code** (type hints, docstrings)
- ✅ **Test coverage** (unit + integration)
- ✅ **Error handling** (try-except, logging)
- ✅ **Configuration management** (.env, config.py)
- ✅ **Clean git history** (meaningful commits)
- ✅ **Modular architecture** (separation of concerns)
- ✅ **User experience** (2 interfaces, examples)

---

## 📞 Contact

For questions about this project:
- Review the documentation
- Check the code examples
- Examine the test cases
- Read the architecture guide

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

**Medical Disclaimer:** This software is for educational purposes only. See full disclaimer in LICENSE file.

---

## 🌟 Acknowledgments

- **LangChain/LangGraph** for the agent framework
- **Ollama** for local LLM infrastructure
- **Streamlit** for rapid UI development
- Medical knowledge resources (educational reference only)

---

**Built with ❤️ and responsibility | January 2026**

*Demonstrating the intersection of AI capability and ethical constraint*
