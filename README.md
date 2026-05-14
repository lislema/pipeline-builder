# CI/CD Pipeline Generator

A Streamlit-based application that generates platform-specific CI/CD pipeline configurations from natural-language descriptions using a local LLM via [Ollama](https://ollama.com).

## Features

- **Natural-language input** — describe the pipeline you want in plain English.
- **Multi-platform support** — generate configurations for GitHub Actions, GitLab CI, Jenkins, CircleCI, Azure DevOps, AWS CodePipeline, TeamCity, Harness, Bitbucket Pipelines, and Argo CD.
- **Live streaming** — tokens stream in real-time as the LLM generates the configuration.
- **Syntax validation** — generated YAML and JSON is validated on the fly so you catch errors immediately.
- **Download-ready** — export the generated file with the correct default filename for each platform.

## Quick Start

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) running locally with at least one model pulled (default: `llama3.2`)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/gen-pipelines.git
cd gen-pipelines

# Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Project Structure

```
.
├── app.py                          # Streamlit frontend
├── config.py                       # Platform definitions and defaults
├── llm_client.py                   # Ollama HTTP client
├── generators/
│   └── pipeline_generator.py       # Prompt builder + LLM orchestration
├── platforms/
│   └── base.py                     # Platform dataclass
├── prompts/
│   └── builder.py                  # System and user prompt construction
├── validators/
│   └── syntax_checker.py           # YAML / JSON / fence stripping
├── tests/                          # Full test suite (100% coverage)
├── pyproject.toml                  # Lint, type-check, and test configuration
└── .github/workflows/ci.yml        # GitHub Actions CI pipeline
```

## Development

### Linting

```bash
ruff check .
```

### Type Checking

```bash
mypy .
```

### Tests

```bash
pytest --cov --cov-fail-under=100
```

### Security Scan

```bash
bandit -r . -c pyproject.toml
```

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Ensure all checks pass (`ruff`, `mypy`, `pytest --cov`, `bandit`).
5. Open a pull request.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
