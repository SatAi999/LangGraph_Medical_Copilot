# Architecture Documentation

## System Overview

The LangGraph Clinical Decision Co-Pilot is a stateful, explainable medical reasoning agent that models real clinical workflows using a graph-based architecture.

## Core Principles

### 1. Stateful Architecture
- **Single Source of Truth**: `MedicalState` TypedDict tracks all information
- **Immutable Updates**: Each node returns state updates, not mutations
- **Audit Trail**: Complete reasoning trace maintained throughout execution

### 2. Safety-First Design
- **Red Flag Detection**: Priority node that can short-circuit workflow
- **Conservative Calibration**: Confidence penalized for uncertainty
- **Mandatory Disclaimer**: Always executed, legally/ethically critical
- **No Direct Diagnosis**: System constraints prevent medical claims

### 3. Explainability
- **Reasoning Trace**: Every decision is documented
- **Node Execution Order**: Shows which nodes ran and when
- **Confidence Factors**: Transparent calculation methodology
- **State Inspection**: Complete state available for audit

## Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│                   Presentation Layer                    │
│  ┌─────────────────────┐  ┌─────────────────────────┐  │
│  │   Streamlit UI      │  │   CLI Interface         │  │
│  │  - Interactive UI   │  │  - Command-line         │  │
│  │  - Visualizations   │  │  - Colored output       │  │
│  │  - JSON export      │  │  - Trace viewing        │  │
│  └─────────────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                  Orchestration Layer                    │
│  ┌──────────────────────────────────────────────────┐  │
│  │            LangGraph Workflow Engine             │  │
│  │  - Conditional edges                             │  │
│  │  - State management                              │  │
│  │  - Node routing                                  │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Business Logic Layer                 │
│  ┌────────────┐ ┌─────────────┐ ┌──────────────────┐  │
│  │  Symptom   │ │  Red Flag   │ │    Follow-Up     │  │
│  │ Extraction │ │  Detection  │ │    Generator     │  │
│  └────────────┘ └─────────────┘ └──────────────────┘  │
│  ┌────────────┐ ┌─────────────┐ ┌──────────────────┐  │
│  │ Condition  │ │ Confidence  │ │ Recommendation   │  │
│  │ Hypothesis │ │ Calibration │ │     Engine       │  │
│  └────────────┘ └─────────────┘ └──────────────────┘  │
│  ┌────────────┐                                        │
│  │ Disclaimer │                                        │
│  └────────────┘                                        │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Integration Layer                    │
│  ┌─────────────────────┐  ┌─────────────────────────┐  │
│  │   LLM Integration   │  │   State Management      │  │
│  │  - Ollama client    │  │  - TypedDict schema     │  │
│  │  - Prompt templates │  │  - Enums & constants    │  │
│  │  - Safety wrappers  │  │  - Validation           │  │
│  └─────────────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Foundation Layer                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │              Local LLM (Ollama)                  │  │
│  │  - LLaMA 3.1 / Mistral / Phi                     │  │
│  │  - Privacy-preserving (no cloud)                 │  │
│  │  - Customizable temperature                      │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Data Flow

### State Schema

```python
class MedicalState(TypedDict):
    # Input
    user_input: str
    conversation_history: List[Dict[str, str]]
    
    # Extracted
    extracted_symptoms: List[str]
    symptom_duration: Optional[str]
    severity_level: SeverityLevel
    patient_context: Dict[str, Any]
    
    # Safety
    red_flags: List[str]
    is_emergency: bool
    
    # Reasoning
    followup_questions: List[str]
    possible_conditions: List[ConditionHypothesis]
    confidence_score: float
    reasoning_trace: List[str]
    
    # Output
    recommendation: str
    recommendation_type: RecommendationType
    disclaimer: str
    
    # Metadata
    node_execution_order: List[str]
    timestamp: str
    requires_followup: bool
```

### Graph Execution Flow

```
User Input
    │
    ▼
[Initialize State]
    │
    ▼
┌─────────────────────┐
│ Symptom Extraction  │ ◄── Extracts symptoms, duration, severity
│ - LLM parsing       │
│ - Normalization     │
│ - Duration extract  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Red Flag Detection  │ ◄── Safety-critical emergency check
│ - Rule-based        │
│ - LLM validation    │
│ - Emergency routing │
└──────────┬──────────┘
           │
    [Is Emergency?]
           │
    ┌──────┴──────┐
    │             │
  [YES]         [NO]
    │             │
    │             ▼
    │     ┌──────────────┐
    │     │  Follow-Up   │ ◄── Generate clarifying questions
    │     │  Generator   │
    │     └──────┬───────┘
    │            │
    │     [Need More Info?]
    │            │
    │      ┌─────┴─────┐
    │      │           │
    │    [YES]       [NO]
    │      │           │
    │   [RETURN]       ▼
    │   [TO USER] ┌──────────┐
    │             │Condition │ ◄── Generate hypotheses
    │             │Hypothesis│
    │             └────┬─────┘
    │                  │
    │                  ▼
    │           ┌─────────────┐
    │           │ Confidence  │ ◄── Calibrate confidence
    │           │ Calibration │
    │           └──────┬──────┘
    │                  │
    ▼                  ▼
┌──────────────────────────┐
│  Recommendation Engine   │ ◄── Generate safe recommendations
│  - Emergency response    │
│  - Urgent care           │
│  - Self-care guidance    │
└────────────┬─────────────┘
             │
             ▼
      ┌─────────────┐
      │ Disclaimer  │ ◄── ALWAYS executed
      └──────┬──────┘
             │
             ▼
         [END] → Return state to user
```

## Node Architecture

### Node Interface

Every node follows this contract:

```python
def node_name(state: MedicalState) -> Dict[str, Any]:
    """
    Pure function that processes state.
    
    Args:
        state: Current medical state (immutable input)
    
    Returns:
        Dictionary of state updates to merge
    """
    # 1. Extract relevant data from state
    # 2. Perform node-specific logic
    # 3. Update reasoning trace
    # 4. Return state updates
    pass
```

### Node Responsibilities

| Node | Input | Output | Purpose |
|------|-------|--------|---------|
| **Symptom Extraction** | user_input | symptoms, duration, severity | Extract & normalize medical information |
| **Red Flag Detection** | symptoms, input | red_flags, is_emergency | Detect medical emergencies |
| **Follow-Up Generator** | symptoms, state | followup_questions | Generate clarifying questions |
| **Condition Hypothesis** | symptoms, context | possible_conditions | Generate condition hypotheses |
| **Confidence Calibration** | hypotheses, info | confidence_score | Calibrate confidence scientifically |
| **Recommendation Engine** | all above | recommendation | Generate safe recommendations |
| **Disclaimer** | (none required) | disclaimer | Add legal/ethical disclaimer |

## LLM Integration

### Prompt Engineering

All LLM prompts include:
1. **System constraints** (no diagnosis, no prescriptions)
2. **Task-specific instructions**
3. **Output format requirements**
4. **Safety reminders**

Example:
```python
template = ChatPromptTemplate.from_messages([
    ("system", """You are a medical reasoning assistant.
    
    CONSTRAINTS:
    - You do NOT diagnose
    - You do NOT prescribe
    - You MUST flag emergencies
    
    {system_context}
    """),
    ("user", "{user_context}")
])
```

### Temperature Settings

- **0.3** (default): Deterministic, consistent medical reasoning
- Lower = more consistent, faster
- Higher = more creative (not desirable for medical use)

## Confidence Calibration Algorithm

```python
calibrated_confidence = (
    base_confidence 
    × completeness_penalty 
    × overlap_penalty 
    × specificity_bonus
)

where:
- completeness_penalty: [0.5-1.0] based on missing information
- overlap_penalty: [0.7-1.0] based on hypothesis overlap
- specificity_bonus: [1.0-1.2] for characteristic symptoms
```

### Factors:

1. **Information Completeness**
   - No symptoms: 0.0
   - 1 symptom: 0.7
   - 2 symptoms: 0.85
   - 3+ symptoms: 1.0
   - Duration unknown: ×0.8
   - Severity unknown: ×0.85

2. **Condition Overlap**
   - 1 hypothesis: 1.0 (no penalty)
   - 2 similar hypotheses: 0.85
   - 3+ similar hypotheses: 0.7

3. **Symptom Specificity**
   - Generic symptoms: 1.0
   - Characteristic symptoms: 1.1-1.2

## Safety Mechanisms

### 1. Red Flag Detection
- **Rule-based** (fast, deterministic)
- **LLM-based** (nuanced, context-aware)
- **Conservative union** (any flag counts)

### 2. Emergency Routing
- Short-circuits normal flow
- Forces emergency recommendation
- Skips follow-up questions

### 3. Confidence Penalties
- Reduces overconfidence
- Accounts for uncertainty
- Prevents false certainty

### 4. Mandatory Disclaimer
- Always executed last
- Cannot be bypassed
- Legally/ethically critical

## Extensibility

### Adding New Nodes

1. Create node function in `src/nodes/`
2. Follow node interface contract
3. Add to `graph.py` imports
4. Add node to graph: `workflow.add_node()`
5. Add edges: `workflow.add_edge()` or `add_conditional_edges()`

### Adding New Red Flags

1. Update `CRITICAL_RED_FLAGS` in `src/state.py`
2. Add category and patterns
3. No code changes needed (rule-based detection uses this)

### Adding New Severity Levels

1. Update `SeverityLevel` enum in `src/state.py`
2. Update severity extraction logic in `symptom_extractor.py`
3. Update recommendation routing in `recommendation_engine.py`

## Performance Considerations

### Latency
- **Symptom Extraction**: ~2-3s (LLM call)
- **Red Flag Detection**: ~1-2s (rules) + ~2-3s (LLM)
- **Condition Hypothesis**: ~3-5s (complex LLM task)
- **Total**: ~10-15s for complete workflow

### Optimization Strategies
1. Use faster/smaller models (phi3)
2. Cache common symptom normalizations
3. Batch LLM calls where possible
4. Reduce temperature for faster sampling

### Scalability
- **Stateless nodes**: Can be parallelized
- **Local LLM**: No API rate limits
- **Memory**: Minimal state size (~10KB per session)

## Security & Privacy

### Data Handling
- **No persistent storage** of medical data
- **Local LLM** (no cloud transmission)
- **Session-based** (cleared on restart)
- **No logging** of PHI (only metadata)

### Compliance Notes
- **Not HIPAA compliant** (demo system)
- **Not FDA approved** (not a medical device)
- **Educational use only**

---

For implementation details, see source code documentation in respective modules.
