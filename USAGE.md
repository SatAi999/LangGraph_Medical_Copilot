# Usage Guide - LangGraph Clinical Decision Co-Pilot

## Table of Contents

1. [Getting Started](#getting-started)
2. [User Interfaces](#user-interfaces)
3. [Understanding Output](#understanding-output)
4. [Example Scenarios](#example-scenarios)
5. [Advanced Features](#advanced-features)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)

## Getting Started

### Prerequisites Check

Before using the system, ensure:
```bash
# Check Python version (need 3.10+)
python --version

# Check Ollama is running
curl http://localhost:11434/api/tags

# List available models
ollama list
```

### First Run

```bash
# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Start Streamlit UI
streamlit run app.py
```

## User Interfaces

### 1. Streamlit Web UI (Recommended)

**Features:**
- Interactive web interface
- Real-time analysis
- Visual timeline
- State inspection
- JSON export
- Session history

**Usage:**
```bash
streamlit run app.py
# Open browser to http://localhost:8501
```

**Interface Overview:**
- **Main Panel**: Input area and results display
- **Sidebar**: Settings, connection status, graph view
- **Right Panel**: Conversation history

**How to Use:**
1. Describe symptoms in the text area
2. Click "Analyze"
3. Review results:
   - Extracted symptoms
   - Severity and duration
   - Red flags (if any)
   - Possible conditions
   - Recommendations
4. Enable "Show Reasoning Trace" in sidebar for explainability
5. Export results as JSON if needed

### 2. Command-Line Interface

**Features:**
- Terminal-based interaction
- Colored output (on supported terminals)
- Conversation history
- Trace viewing

**Usage:**
```bash
python src/main.py
```

**Commands:**
- `help` - Show available commands
- `graph` - Display workflow visualization
- `clear` - Clear conversation history
- `quit` - Exit application

**Example Session:**
```
You: I have a headache and fever for 2 days
⚙️ Analyzing symptoms...

CLINICAL REASONING RESULTS
============================

🧾 Observed Symptoms:
   • headache
   • fever

⏱️  Duration: 2 day(s)
📊 Severity: mild

⚠️  Red Flags: None detected

🧠 Possible Conditions (Hypotheses, NOT Diagnoses):
   1. Viral infection (Common cold/flu)
      Confidence: 75%
      Reasoning: Headache and fever are common symptoms...

...
```

### 3. Python API

**For Integration:**

```python
from src.graph import run_medical_reasoning

# Run analysis
result = run_medical_reasoning("I have chest pain")

# Access results
symptoms = result["extracted_symptoms"]
is_emergency = result["is_emergency"]
recommendation = result["recommendation"]
```

## Understanding Output

### Output Components

#### 1. Observed Symptoms
**What it is:** Extracted and normalized symptoms from your input

**Example:**
```
🧾 Observed Symptoms:
   • headache
   • fever
   • fatigue
```

**Note:** The system normalizes colloquial terms to medical terminology.

#### 2. Duration & Severity
**What it is:** Temporal information and intensity assessment

**Example:**
```
⏱️  Duration: 2 day(s)
📊 Severity: moderate
```

**Severity Levels:**
- `mild` - Minor discomfort
- `moderate` - Noticeable impact
- `severe` - Significant distress
- `critical` - Life-threatening

#### 3. Red Flags
**What it is:** Emergency indicators detected

**Example (Emergency):**
```
⚠️  RED FLAGS DETECTED:
   🚨 CARDIAC: chest pain
   🚨 CARDIAC: pain radiating to arm
```

**Example (No Emergency):**
```
⚠️  Red Flags: None detected
```

#### 4. Possible Conditions
**What it is:** Hypothetical conditions that could explain symptoms (NOT diagnoses)

**Example:**
```
🧠 Possible Conditions (Hypotheses, NOT Diagnoses):
   1. Viral upper respiratory infection (Common Cold)
      Confidence: 75%
      Reasoning: Headache, fever, and fatigue are typical symptoms
                 of viral infections. Duration of 2 days is consistent
                 with early-stage cold.
      Supporting Symptoms: headache, fever, fatigue
      Typical Duration: 7-10 days
```

**Understanding Confidence:**
- 70-100%: Strong match with symptoms
- 40-69%: Moderate match
- 0-39%: Weak match or insufficient information

#### 5. Recommendation
**What it is:** Suggested next steps based on analysis

**Types:**
- **🚨 Emergency**: Call 911 immediately
- **⚠️ Urgent Care**: Seek care within hours
- **📅 Schedule Appointment**: See doctor within days
- **🏠 Self-Care**: Monitor at home with self-care
- **👁️ Monitor**: Watch for changes

**Example (Self-Care):**
```
🩺 Recommended Next Step:
Based on your mild symptoms, consider these self-care measures:
- Get adequate rest
- Stay hydrated
- Monitor symptoms
- Consult a doctor if symptoms worsen or persist beyond 7 days
```

#### 6. Medical Disclaimer
**What it is:** Legal and ethical notice (always present)

```
⚠️ MEDICAL DISCLAIMER ⚠️

This system provides DECISION SUPPORT ONLY and does NOT:
• Diagnose medical conditions
• Prescribe treatments or medications
...
```

### Explainability Features

#### Reasoning Timeline
Shows which nodes executed:

```
🔄 Reasoning Timeline
Step 1: Symptom Extraction
Step 2: Red Flag Detection
Step 3: Follow-Up Generator
Step 4: Condition Hypothesis
Step 5: Confidence Calibration
Step 6: Recommendation Engine
Step 7: Disclaimer
```

#### Reasoning Trace
Shows decision-making process:

```
🧩 Reasoning Trace
1. Extracted 3 symptom(s): headache, fever, fatigue. Duration: 2 day(s). Severity: mild.
2. No red flags detected. Proceeding with standard assessment.
3. Sufficient information gathered. Proceeding to condition hypothesis.
4. Generated 2 condition hypothesis/es. Top possibility: Viral infection (confidence: 0.75)
5. Confidence calibration applied. Overall confidence: 0.68
6. Recommendation type: self_care. Based on: emergency=False, severity=mild, confidence=0.68
7. Medical disclaimer added.
```

## Example Scenarios

### Scenario 1: Simple Common Symptoms

**Input:**
```
I have a headache and mild fever for 2 days
```

**Expected Output:**
- Symptoms: headache, fever
- Severity: mild
- Red flags: None
- Possible conditions: Viral infection, tension headache
- Recommendation: Self-care, monitor symptoms

### Scenario 2: Emergency Detection

**Input:**
```
sudden severe chest pain radiating to my left arm
```

**Expected Output:**
- Symptoms: severe chest pain, radiating pain
- Severity: severe
- Red flags: CARDIAC emergency indicators
- Emergency: YES
- Recommendation: CALL 911 IMMEDIATELY

### Scenario 3: Follow-Up Questions

**Input:**
```
I'm not feeling well
```

**Expected Output:**
- Follow-up questions:
  1. What specific symptoms are you experiencing?
  2. How long have you been feeling unwell?
  3. On a scale of mild to severe, how would you rate your discomfort?

**Next Steps:**
Answer the questions with more detail for better assessment.

### Scenario 4: Moderate Infection

**Input:**
```
fever of 101F, severe sore throat, and difficulty swallowing for 3 days
```

**Expected Output:**
- Symptoms: fever, sore throat, difficulty swallowing
- Severity: moderate to severe
- Possible conditions: Strep throat, tonsillitis
- Recommendation: Schedule doctor appointment within 1-2 days

## Advanced Features

### 1. State Inspection

**In Streamlit:**
- Enable "Show State Inspector" in sidebar
- Expand to view complete JSON state
- Shows all internal reasoning data

**Use Cases:**
- Debugging
- Understanding decisions
- Audit trail
- Research/analysis

### 2. JSON Export

**How to Use:**
1. After analysis completes, click "Export JSON"
2. Saves complete reasoning state
3. Includes all metadata

**Export Contents:**
```json
{
  "timestamp": "2026-01-06T10:30:00",
  "user_input": "headache and fever",
  "extracted_symptoms": ["headache", "fever"],
  "possible_conditions": [...],
  "reasoning_trace": [...],
  "node_execution_order": [...]
}
```

### 3. Conversation History

**Streamlit:**
- Automatic session history in right panel
- Shows last 10 exchanges
- Timestamps included

**CLI:**
- Maintains history during session
- Use `clear` to reset

**Use Cases:**
- Multi-turn clarification
- Symptom progression tracking
- Context for follow-up questions

### 4. Graph Visualization

**View Workflow:**
- CLI: Type `graph`
- Streamlit: Sidebar → "View Workflow Graph"

**Shows:**
- Node connections
- Conditional routing
- Emergency paths

## Best Practices

### Input Best Practices

#### ✅ Good Inputs:
```
"I have a severe headache, fever of 102F, and stiff neck for 1 day"
"Chest pain radiating to left arm that started 30 minutes ago"
"Mild stomach ache and nausea after eating 2 hours ago"
```

**Why Good:**
- Specific symptoms
- Duration included
- Severity mentioned
- Clear description

#### ❌ Poor Inputs:
```
"I feel bad"
"Something is wrong"
"Help"
```

**Why Poor:**
- Too vague
- No symptoms
- Requires extensive follow-up

### Usage Tips

1. **Be Specific:**
   - Describe exact symptoms
   - Include severity (mild/moderate/severe)
   - Mention duration (hours/days/weeks)
   - Note any triggers or patterns

2. **Include Context:**
   - Recent activities
   - Associated symptoms
   - Previous similar episodes
   - Changes over time

3. **For Emergencies:**
   - Call 911 FIRST, use system second
   - Don't delay emergency care
   - System is educational only

4. **Multi-Turn Conversations:**
   - Answer follow-up questions fully
   - Provide additional details when asked
   - Don't repeat information already given

5. **Understanding Limitations:**
   - This is decision support, not diagnosis
   - Always consult real doctors
   - Use for educational understanding
   - Don't make medical decisions based solely on this

## Troubleshooting

### Common Issues

#### "Cannot connect to Ollama"
**Solutions:**
1. Start Ollama: `ollama serve`
2. Check URL: Should be `http://localhost:11434`
3. Verify firewall settings
4. Check Ollama is installed

#### "Model not found"
**Solutions:**
1. Pull model: `ollama pull llama3.1:8b`
2. List models: `ollama list`
3. Update .env with correct model name

#### Slow Performance
**Solutions:**
1. Use smaller model: `ollama pull phi3:latest`
2. Close other applications
3. Check system resources
4. Reduce complexity of queries

#### Unexpected Results
**Solutions:**
1. Be more specific in input
2. Check reasoning trace for explanation
3. Try rephrasing symptoms
4. Enable state inspector for debugging

#### Empty Results
**Solutions:**
1. Check Ollama connection
2. View logs in `logs/` directory
3. Run example cases to verify setup
4. Check for error messages

### Getting Help

1. **Check Documentation:**
   - README.md
   - QUICKSTART.md
   - ARCHITECTURE.md

2. **Run Examples:**
   ```bash
   python examples/example_cases.py --all
   ```

3. **Enable Verbose Logging:**
   - Edit .env: `LOG_LEVEL=DEBUG`
   - Check logs in `logs/` directory

4. **State Inspection:**
   - Enable in Streamlit sidebar
   - Review complete reasoning state

## Safety Reminders

⚠️ **CRITICAL REMINDERS:**

1. **This is NOT a medical device**
2. **Do NOT use for actual medical decisions**
3. **Always consult healthcare professionals**
4. **In emergencies, call 911/112 immediately**
5. **Do not delay real medical care**

This system is for:
- ✅ Educational purposes
- ✅ Understanding medical reasoning
- ✅ Demonstrating AI capabilities
- ✅ Portfolio/demonstration

This system is NOT for:
- ❌ Actual medical diagnosis
- ❌ Treatment decisions
- ❌ Emergency medical response
- ❌ Replacing doctors

---

For more information, see [README.md](README.md) and [ARCHITECTURE.md](ARCHITECTURE.md).
