# Contributing to LangGraph Clinical Decision Co-Pilot

Thank you for your interest in contributing! This project demonstrates advanced LangGraph patterns for stateful, explainable AI systems.

## How to Contribute

### Reporting Issues

When reporting issues, please include:
- Python version
- Ollama version and model
- Operating system
- Complete error message
- Steps to reproduce
- Expected vs actual behavior

### Code Contributions

This is primarily a demonstration/portfolio project. Contributions are welcome in these areas:

#### 1. New Medical Scenarios
- Add test cases in `examples/example_cases.py`
- Ensure they follow medical safety constraints
- Include expected outcomes

#### 2. LangGraph Pattern Improvements
- Enhanced conditional routing
- Better state management
- Optimized node architecture

#### 3. LLM Integration
- Support for additional local models
- Alternative prompt engineering approaches
- Better confidence calibration

#### 4. UI/UX Enhancements
- Streamlit visualizations
- Better explainability displays
- Additional export formats

#### 5. Testing
- Unit tests for nodes
- Integration tests for graph
- Performance benchmarks

### Development Setup

```bash
# Clone repository
git clone <repo-url>
cd LangGraph_Medical_Copilot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8

# Run tests
pytest tests/ -v

# Format code
black src/ tests/ examples/

# Lint code
flake8 src/ tests/ examples/
```

### Code Style

- **PEP 8** compliance
- **Black** formatter (line length 100)
- **Type hints** for all functions
- **Docstrings** (Google style) for all public functions
- **Comments** for complex logic

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Ensure all tests pass
6. Format code with Black
7. Update documentation if needed
8. Commit with clear messages
9. Push to your fork
10. Open a Pull Request

### Commit Message Format

```
type: brief description

Longer explanation if needed.

- Bullet points for details
- Reference issues: #123
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## Medical Safety Guidelines

**CRITICAL**: All contributions must maintain medical safety:

### Must NOT add:
- ❌ Direct diagnosis capabilities
- ❌ Medication prescriptions
- ❌ Treatment recommendations
- ❌ Medical certainty claims
- ❌ Bypass of disclaimer

### Must maintain:
- ✅ Red flag detection
- ✅ Emergency routing
- ✅ Confidence calibration
- ✅ Explainability
- ✅ Medical disclaimer

### Testing Requirements

All medical logic changes must include:
1. Unit tests for the node/function
2. Integration test for graph flow
3. Example case demonstrating behavior
4. Documentation of medical reasoning

## Documentation

Update documentation when:
- Adding new nodes
- Changing graph structure
- Modifying state schema
- Adding new features
- Changing configuration

Files to update:
- `README.md` (user-facing)
- `ARCHITECTURE.md` (technical)
- `QUICKSTART.md` (getting started)
- Inline code comments
- Docstrings

## Areas for Improvement

### High Priority
- [ ] Better multi-turn conversation handling
- [ ] Enhanced confidence calibration
- [ ] More comprehensive red flag patterns
- [ ] Improved symptom normalization
- [ ] Better LLM prompt engineering

### Medium Priority
- [ ] Support for additional languages
- [ ] Voice input/output
- [ ] Medical knowledge base integration
- [ ] Better visualization of reasoning
- [ ] Performance optimizations

### Low Priority
- [ ] Alternative LLM backends
- [ ] Cloud deployment guides
- [ ] Mobile UI
- [ ] Multilingual support

## Questions?

- Open an issue for questions
- Check existing issues first
- Be respectful and professional
- Remember: this is a demonstration project

## Legal & Ethical

By contributing, you agree:
- Your code follows medical safety constraints
- Your code is your own or properly licensed
- You accept the project's MIT license
- You understand this is educational/demonstration only
- You will not add capabilities that could cause medical harm

## Recognition

Contributors will be acknowledged in:
- README.md Contributors section
- Release notes for significant contributions

Thank you for helping make this a better demonstration of responsible AI in healthcare!

---

**Remember**: This is a portfolio/demonstration project showcasing LangGraph and responsible AI design. Medical accuracy is important for demonstration purposes, but this is NOT a production medical system.
