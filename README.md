# CLI-AGENT

A modular command-line AI assistant that can take notes, send WhatsApp messages, and generate intelligent responses using Groq LLM.

[![CI](https://github.com/Soumitra-04/CLI-AGENT/actions/workflows/ci.yml/badge.svg)](https://github.com/Soumitra-04/CLI-AGENT/actions/workflows/ci.yml)

## Capabilities

- 📝 **Timestamped Notes**: Save notes locally with automatic date and time.
- 💬 **WhatsApp Automation**: Send messages via WhatsApp Web with input validation.
- 🧠 **AI Chat**: Engage in intelligent conversations powered by Groq LLM.

## Prerequisites

- Python 3.9 or higher
- A [Groq API Key](https://console.groq.com/) for AI features.

## Installation

```bash
# Clone the repository
git clone https://github.com/Soumitra-04/CLI-AGENT.git
cd CLI-AGENT

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Or `venv\Scripts\activate` on Windows

# Install in editable mode
pip install -e .
```

## Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and add your `GROQ_API_KEY`.

## Usage

Run the agent:

```bash
cli-agent
```

Follow the prompts to create notes, send messages, or chat with the AI.

## Project Structure

```text
src/cli_agent/
├── ai/           # AI service layer
├── tools/        # Notes and WhatsApp integration
├── utils/        # Logging and config utilities
├── main.py       # CLI interface
└── brain.py      # Intent routing logic
```

## Development

### Local setup

```bash
# Clone the repository
git clone https://github.com/Soumitra-04/CLI-AGENT.git
cd CLI-AGENT

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Or `venv\Scripts\activate` on Windows

# Install in editable mode with development dependencies
pip install -e ".[dev]"
```

### Running tests

```bash
pytest
```

### Running Ruff linting and formatting

```bash
ruff check .
ruff format --check
```

### Building the package

```bash
python -m build
```

This generates distribution artifacts under `dist/`.

## Roadmap

- AI-generated WhatsApp messages.
- Voice input and output.
- Enhanced memory management.

---
*Built with simplicity and reliability in mind.*
