# Quick Start Guide

## Prerequisites

1. **Python 3.10+** installed on your system
2. **Ollama** installed and running locally

## Installation Steps

### 1. Install Ollama

#### Windows
```bash
# Download from https://ollama.ai and run installer
```

#### macOS
```bash
brew install ollama
```

#### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Pull LLM Model

```bash
# Recommended: LLaMA 3.1 8B
ollama pull llama3.1:8b

# Alternative models:
ollama pull mistral:latest
ollama pull phi3:latest
```

### 3. Start Ollama Service

```bash
ollama serve
```

Leave this running in a terminal.

### 4. Clone and Setup Project

```bash
# Navigate to project directory
cd LangGraph_Medical_Copilot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 5. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env if needed (default settings work for local Ollama)
```

## Running the Application

### Option 1: Streamlit UI (Recommended)

```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501`

### Option 2: Command Line Interface

```bash
python src/main.py
```

### Option 3: Run Example Cases

```bash
# Run all example test cases
python examples/example_cases.py --all

# Run specific case
python examples/example_cases.py --case 1

# Export sample output
python examples/example_cases.py --export
```

## First Steps

### Streamlit UI
1. Open browser to `http://localhost:8501`
2. Check sidebar for connection status (should show "Connected to Ollama")
3. Enter symptoms in the text area
4. Click "Analyze"
5. View results with confidence scores and recommendations

### CLI
1. Run `python src/main.py`
2. Type `help` to see available commands
3. Describe symptoms naturally
4. View formatted output with reasoning trace

## Example Queries

Try these example inputs:

1. **Simple symptoms:**
   ```
   I have a headache and mild fever for 2 days
   ```

2. **Emergency scenario:**
   ```
   sudden severe chest pain radiating to my left arm
   ```

3. **Follow-up test:**
   ```
   I'm not feeling well
   ```
   (System should ask clarifying questions)

4. **Detailed scenario:**
   ```
   High fever of 102F, severe sore throat, difficulty swallowing, and fatigue for 3 days
   ```

## Troubleshooting

### "Cannot connect to Ollama"
- Ensure Ollama is running: `ollama serve`
- Check URL in `.env`: `OLLAMA_BASE_URL=http://localhost:11434`
- Verify model is pulled: `ollama list`

### "Model not found"
- Pull the model: `ollama pull llama3.1:8b`
- Or change model in `.env`: `OLLAMA_MODEL=mistral:latest`

### Slow responses
- Use a smaller model: `ollama pull phi3:latest`
- Reduce temperature in code (makes responses faster but less creative)

### Import errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_nodes.py -v

# Run with coverage
pytest tests/ --cov=src
```

## Next Steps

1. ✅ Verify connection to Ollama
2. ✅ Run example cases to see the system in action
3. ✅ Try the Streamlit UI for best experience
4. ✅ Review the graph visualization to understand workflow
5. ✅ Experiment with different symptom descriptions

## Getting Help

- Check `README.md` for detailed documentation
- View graph structure: Type `graph` in CLI
- Enable trace mode in Streamlit sidebar for debugging
- Review logs in `logs/` directory

---

**Remember:** This is a demonstration tool for educational purposes. Always consult healthcare professionals for medical advice.
