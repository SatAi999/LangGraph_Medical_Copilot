# System Diagrams & Visualizations

## 1. High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACES                          │
├────────────────────────────┬────────────────────────────────────┤
│     Streamlit Web UI       │        CLI Interface               │
│  • Interactive forms       │  • Colored terminal output         │
│  • Visual timeline         │  • Command-based                   │
│  • JSON export             │  • Conversation history            │
│  • State inspector         │  • Graph visualization             │
└────────────────┬───────────┴───────────────┬────────────────────┘
                 │                           │
                 └───────────┬───────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────────┐
│                   LANGGRAPH ORCHESTRATOR                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Conditional Edge Router                                   │ │
│  │  • Emergency detection → Emergency path                    │ │
│  │  • Follow-up needed → Return to user                       │ │
│  │  • Analysis complete → Recommendation                      │ │
│  └────────────────────────────────────────────────────────────┘ │
└───────────────────────────┬──────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
┌───────────▼─────┐ ┌──────▼──────┐ ┌─────▼──────────┐
│   Symptom       │ │  Red Flag   │ │   Follow-Up    │
│  Extraction     │ │  Detection  │ │   Generator    │
│                 │ │             │ │                │
│ • LLM parsing   │ │ • Rule-     │ │ • Question     │
│ • Normalization │ │   based     │ │   generation   │
│ • Duration      │ │ • LLM       │ │ • Context-     │
│ • Severity      │ │   check     │ │   aware        │
└─────────────────┘ └─────────────┘ └────────────────┘
            │               │               │
            └───────────────┼───────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
┌───────────▼──────┐ ┌─────▼──────────┐ ┌──▼─────────────┐
│   Condition      │ │  Confidence    │ │ Recommendation │
│   Hypothesis     │ │  Calibration   │ │     Engine     │
│                  │ │                │ │                │
│ • LLM reasoning  │ │ • Completeness │ │ • Safety-first │
│ • Multiple       │ │ • Overlap      │ │ • Type routing │
│   hypotheses     │ │ • Specificity  │ │ • LLM guidance │
│ • Confidence     │ │ • Penalties    │ │                │
└──────────────────┘ └────────────────┘ └────────────────┘
            │               │               │
            └───────────────┼───────────────┘
                            │
                    ┌───────▼────────┐
                    │   Disclaimer   │
                    │   (Mandatory)  │
                    │                │
                    │ • Legal notice │
                    │ • Always runs  │
                    └───────┬────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│                      STATE MANAGEMENT                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  MedicalState (TypedDict)                                  │ │
│  │  • user_input, extracted_symptoms, severity_level          │ │
│  │  • red_flags, is_emergency, followup_questions             │ │
│  │  • possible_conditions, confidence_score                   │ │
│  │  • recommendation, reasoning_trace, node_execution_order   │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│                    LLM INTEGRATION LAYER                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Ollama (Local LLM)                                        │ │
│  │  • LLaMA 3.1 / Mistral / Phi                               │ │
│  │  • Privacy-preserving (no cloud)                           │ │
│  │  • Temperature 0.3 (deterministic)                         │ │
│  │  • Medical safety prompts                                  │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. Detailed Graph Workflow

```
                    ┌─────────────────┐
                    │   USER INPUT    │
                    │  "I have chest  │
                    │   pain..."      │
                    └────────┬────────┘
                             │
                             ▼
                 ┌───────────────────────┐
                 │  SYMPTOM EXTRACTION   │
                 │  ───────────────────  │
                 │  Extract:             │
                 │  • Symptoms           │
                 │  • Duration           │
                 │  • Severity           │
                 │  • Patient context    │
                 └───────────┬───────────┘
                             │
                             ▼
                 ┌───────────────────────┐
                 │  RED FLAG DETECTION   │
                 │  ───────────────────  │
                 │  Check for:           │
                 │  • Cardiac emergency  │
                 │  • Stroke signs       │
                 │  • Severe trauma      │
                 │  • Other emergencies  │
                 └───────────┬───────────┘
                             │
                      ┌──────┴──────┐
                      │  EMERGENCY? │
                      └──────┬──────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                  [YES]             [NO]
                    │                 │
        ┌───────────▼──────────┐      │
        │  EMERGENCY RESPONSE  │      │
        │  ──────────────────  │      │
        │  • Skip other nodes  │      │
        │  • Emergency msg     │      │
        │  • Call 911          │      │
        └───────────┬──────────┘      │
                    │                 │
                    │          ┌──────▼────────┐
                    │          │   FOLLOW-UP   │
                    │          │   GENERATOR   │
                    │          │   ─────────   │
                    │          │   Need more   │
                    │          │   info?       │
                    │          └──────┬────────┘
                    │                 │
                    │          ┌──────┴──────┐
                    │          │  COMPLETE?  │
                    │          └──────┬──────┘
                    │                 │
                    │        ┌────────┴────────┐
                    │        │                 │
                    │      [YES]             [NO]
                    │        │                 │
                    │        │          ┌──────▼──────────┐
                    │        │          │  RETURN TO USER │
                    │        │          │  (Ask follow-up)│
                    │        │          └─────────────────┘
                    │        │
                    │  ┌─────▼──────────┐
                    │  │   CONDITION    │
                    │  │   HYPOTHESIS   │
                    │  │   ──────────   │
                    │  │   Generate 2-4 │
                    │  │   hypotheses   │
                    │  │   with reasons │
                    │  └─────┬──────────┘
                    │        │
                    │  ┌─────▼──────────┐
                    │  │  CONFIDENCE    │
                    │  │  CALIBRATION   │
                    │  │  ────────────  │
                    │  │  Apply:        │
                    │  │  • Completeness│
                    │  │  • Overlap     │
                    │  │  • Specificity │
                    │  └─────┬──────────┘
                    │        │
                    │  ┌─────▼──────────┐
                    │  │ RECOMMENDATION │
                    │  │ ENGINE         │
                    │  │ ────────────── │
                    │  │ Determine:     │
                    │  │ • Self-care    │
                    │  │ • Appointment  │
                    │  │ • Urgent care  │
                    │  └─────┬──────────┘
                    │        │
                    └────────┴────────┐
                                      │
                          ┌───────────▼────────────┐
                          │     DISCLAIMER         │
                          │     ──────────         │
                          │  Medical disclaimer    │
                          │  (ALWAYS executes)     │
                          └───────────┬────────────┘
                                      │
                          ┌───────────▼────────────┐
                          │    FINAL OUTPUT        │
                          │  • Symptoms summary    │
                          │  • Hypotheses          │
                          │  • Recommendation      │
                          │  • Disclaimer          │
                          │  • Reasoning trace     │
                          └────────────────────────┘
```

---

## 3. State Evolution Diagram

```
INITIAL STATE                     AFTER SYMPTOM EXTRACTION
─────────────                     ────────────────────────
user_input: "headache..."         user_input: "headache..."
extracted_symptoms: []            extracted_symptoms: ["headache", "fever"]
severity_level: unknown           severity_level: mild
red_flags: []                     symptom_duration: "2 days"
confidence_score: 0.0             patient_context: {age_group: "adult"}
                                  reasoning_trace: ["Extracted 2 symptoms..."]
                                  node_execution_order: ["symptom_extraction"]
            │
            ▼
AFTER RED FLAG DETECTION          AFTER HYPOTHESIS GENERATION
────────────────────────          ───────────────────────────
... (previous state)              ... (previous state)
red_flags: []                     possible_conditions: [
is_emergency: False                 {
reasoning_trace: [                    condition_name: "Viral infection",
  "Extracted 2 symptoms...",          confidence: 0.75,
  "No red flags detected"             reasoning: "Typical symptoms...",
]                                     supporting_symptoms: ["headache", "fever"]
node_execution_order: [             }
  "symptom_extraction",           ]
  "red_flag_detection"            reasoning_trace: ["...", "Generated 1 hypothesis..."]
]                                 node_execution_order: [..., "condition_hypothesis"]
            │
            ▼
AFTER CONFIDENCE CALIBRATION      FINAL STATE
────────────────────────────      ───────────
... (previous state)              ... (all previous)
possible_conditions: [            recommendation: "Rest and monitor..."
  {                               recommendation_type: "self_care"
    condition_name: "...",        disclaimer: "⚠️ MEDICAL DISCLAIMER..."
    confidence: 0.68  ←───        reasoning_trace: [complete trace]
  }                               node_execution_order: [all 7 nodes]
]                                 timestamp: "2026-01-06T..."
confidence_score: 0.68
```

---

## 4. Confidence Calibration Algorithm

```
                         BASE CONFIDENCE
                         (from hypothesis)
                               │
                               │  e.g., 0.80
                               ▼
                    ┌──────────────────────┐
                    │  COMPLETENESS CHECK  │
                    └──────────┬───────────┘
                               │
            ┌──────────────────┼──────────────────┐
            │                  │                  │
     ┌──────▼─────┐    ┌──────▼─────┐    ┌──────▼─────┐
     │ Symptoms   │    │  Duration  │    │  Severity  │
     │  Count     │    │   Known?   │    │   Known?   │
     └──────┬─────┘    └──────┬─────┘    └──────┬─────┘
            │                 │                  │
         0-3 = 0.7         unknown = 0.8      unknown = 0.85
         3+ = 1.0          known = 1.0        known = 1.0
            │                 │                  │
            └─────────────────┼──────────────────┘
                              │
                      Average = 0.85
                              │
                              ▼
                    ┌──────────────────────┐
                    │   OVERLAP PENALTY    │
                    └──────────┬───────────┘
                               │
                Multiple similar hypotheses?
                    1 hypothesis = 1.0
                    2-3 similar = 0.85
                    3+ similar = 0.7
                               │
                           = 0.85
                               │
                               ▼
                    ┌──────────────────────┐
                    │  SPECIFICITY BONUS   │
                    └──────────┬───────────┘
                               │
                Characteristic symptoms present?
                    Generic = 1.0
                    Specific = 1.1-1.2
                               │
                           = 1.0
                               │
                               ▼
                    ┌──────────────────────┐
                    │   FINAL CALCULATION  │
                    │                      │
                    │  0.80 × 0.85 × 0.85  │
                    │       × 1.0          │
                    │                      │
                    │     = 0.578          │
                    │    ≈ 0.58 (58%)      │
                    └──────────────────────┘
```

---

## 5. Emergency Detection Flow

```
                    USER INPUT
                        │
                        ▼
        ┌───────────────────────────────┐
        │    RULE-BASED DETECTION       │
        │  ───────────────────────────  │
        │  Check keywords:              │
        │  • "chest pain"               │
        │  • "can't breathe"            │
        │  • "severe headache"          │
        │  • "unconscious"              │
        │  • etc. (50+ patterns)        │
        └───────────┬───────────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  Flags found? │
            └───────┬───────┘
                    │
         ┌──────────┴──────────┐
         │                     │
       [YES]                 [NO]
         │                     │
         │                     ▼
         │          ┌──────────────────────┐
         │          │  LLM-BASED CHECK     │
         │          │  ──────────────────  │
         │          │  Analyze context:    │
         │          │  "Does this sound    │
         │          │   like emergency?"   │
         │          └──────────┬───────────┘
         │                     │
         │          ┌──────────┴──────────┐
         │          │                     │
         │        [YES]                 [NO]
         │          │                     │
         └──────────┴─────────────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  EMERGENCY =  │
            │     TRUE      │
            └───────┬───────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │   SHORT-CIRCUIT TO:           │
        │   EMERGENCY RESPONSE NODE     │
        │                               │
        │   Skip:                       │
        │   • Follow-up questions       │
        │   • Hypothesis generation     │
        │   • Confidence calibration    │
        │                               │
        │   Output:                     │
        │   🚨 CALL 911 NOW             │
        └───────────────────────────────┘
```

---

## 6. Data Flow Through Nodes

```
INPUT: "I have severe chest pain radiating to my left arm"
│
├─► SYMPTOM EXTRACTION
│   └─► extracted_symptoms: ["severe chest pain", "radiating pain"]
│   └─► severity_level: "severe"
│   └─► symptom_duration: "unknown"
│
├─► RED FLAG DETECTION
│   └─► red_flags: ["CARDIAC: chest pain", "CARDIAC: radiating to arm"]
│   └─► is_emergency: True
│   └─► reasoning: "⚠️ DETECTED 2 RED FLAG(S)... CLASSIFIED AS EMERGENCY"
│
├─► EMERGENCY RESPONSE (short-circuit)
│   └─► recommendation_type: "emergency"
│   └─► recommendation: "🚨 MEDICAL EMERGENCY DETECTED\n
│                        IMMEDIATE ACTION REQUIRED:\n
│                        • Call emergency services (911) NOW..."
│
└─► DISCLAIMER
    └─► disclaimer: "⚠️ MEDICAL DISCLAIMER..."
    └─► Final output ready

───────────────────────────────────────────────────────────

INPUT: "I have a mild headache for 2 days"
│
├─► SYMPTOM EXTRACTION
│   └─► extracted_symptoms: ["headache"]
│   └─► severity_level: "mild"
│   └─► symptom_duration: "2 days"
│
├─► RED FLAG DETECTION
│   └─► red_flags: []
│   └─► is_emergency: False
│   └─► reasoning: "No red flags detected"
│
├─► FOLLOW-UP GENERATOR
│   └─► requires_followup: False (enough info)
│   └─► followup_questions: []
│
├─► CONDITION HYPOTHESIS
│   └─► possible_conditions: [
│         {condition_name: "Tension headache", confidence: 0.70},
│         {condition_name: "Viral infection", confidence: 0.55}
│       ]
│
├─► CONFIDENCE CALIBRATION
│   └─► confidence_score: 0.58 (calibrated from 0.70)
│   └─► reasoning: "Calibrated for: symptom count=1, duration=known..."
│
├─► RECOMMENDATION ENGINE
│   └─► recommendation_type: "self_care"
│   └─► recommendation: "Based on your mild symptoms, consider rest..."
│
└─► DISCLAIMER
    └─► disclaimer: "⚠️ MEDICAL DISCLAIMER..."
    └─► Final output ready
```

---

## 7. UI Component Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     STREAMLIT APPLICATION                      │
├────────────────────────────────────────────────────────────────┤
│  HEADER                                                        │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  🏥 Clinical Decision Co-Pilot                           │ │
│  │  ⚠️ MEDICAL DISCLAIMER (always visible)                  │ │
│  └──────────────────────────────────────────────────────────┘ │
├────────────────────────────────────────────────────────────────┤
│  SIDEBAR                       │  MAIN PANEL                   │
│  ┌──────────────────────────┐  │  ┌──────────────────────────┐│
│  │ ⚙️ Settings              │  │  │ 💬 Input Area            ││
│  │ • Connection status      │  │  │ [Text box]               ││
│  │ • Show trace             │  │  │ [Analyze button]         ││
│  │ • Show timeline          │  │  │ [Export JSON]            ││
│  │ • Show state             │  │  └──────────────────────────┘│
│  │                          │  │  ┌──────────────────────────┐│
│  │ 📊 Session Info          │  │  │ 📋 Results               ││
│  │ • Exchanges count        │  │  │ • Symptoms               ││
│  │ • Start time             │  │  │ • Red flags              ││
│  │ [Clear History]          │  │  │ • Conditions             ││
│  │                          │  │  │ • Confidence             ││
│  │ 📊 Graph View            │  │  │ • Recommendation         ││
│  │ [View Workflow]          │  │  └──────────────────────────┘│
│  └──────────────────────────┘  │  ┌──────────────────────────┐│
│                                │  │ 🔄 Timeline              ││
│  RIGHT PANEL                   │  │ Step 1 → Step 2 → ...    ││
│  ┌──────────────────────────┐  │  └──────────────────────────┘│
│  │ 📜 History               │  │  ┌──────────────────────────┐│
│  │ You: "headache..."       │  │  │ 🧩 Reasoning Trace       ││
│  │ Assistant: "Rest..."     │  │  │ 1. Extracted...          ││
│  │ ...                      │  │  │ 2. No red flags...       ││
│  └──────────────────────────┘  │  └──────────────────────────┘│
│                                                                 │
│  FOOTER                                                         │
│  Built with ❤️ | Educational purposes only                     │
└────────────────────────────────────────────────────────────────┘
```

---

These diagrams provide visual understanding of the system's architecture, data flow, and reasoning processes.
