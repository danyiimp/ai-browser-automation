# AI Browser Automation

An intelligent browser automation agent powered by LangGraph and Playwright that can perform web tasks through natural language instructions.

## Key Features

- **Natural Language Control**: Describe web tasks in natural language and let AI handle the automation

- **Safety Guardrails**: Built-in LLM-powered and regex safety classifier to prevent malicious or unsafe actions

- **Human-in-the-Loop**: Agent can request human assistance when uncertain about decisions

- **MCP Integration**: Uses Model Context Protocol for Playwright browser control

- **Persistent sessions**: The user can log in manually, the agent continues to work (In this demo, it is available after a simple request: open google.com)

## Installation

### Prerequisites

- [uv](https://github.com/astral-sh/uv)

### Steps

1. Clone the repository:

```bash
git clone git@github.com:danyiimp/ai-browser-automation.git
cd ai-browser-automation
```

2. Install dependencies:

```bash
uv sync
```

3. Configure environment variables:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```env
OPENAI_API_KEY=your_openai_api_key_here

LLM_PROVIDER=openai
LLM_MODEL=gpt-5-mini

GUARDRAIL_LLM_PROVIDER=openai
GUARDRAIL_LLM_MODEL=gpt-4o-mini
```

## Quick Start

Run the CLI agent:

```bash
uv run main.py
```

### Example Tasks

Once running, you can give natural language instructions:

```
Enter task: Go to github.com and search for "langchain"
Enter task: Navigate to google.com and find the weather in San Francisco
```

Type `quit`, `exit`, or `q` to exit.

## Architecture

- **LangGraph**: Orchestrates the agent workflow with stateful graph execution
- **LangChain**: Provides LLM integration and tool management
- **Playwright MCP**: Browser automation through Model Context Protocol
- **Safety Classifier**: Validates requests before execution to prevent harmful actions
- **Rich UI**: Terminal interface with formatted output and interactive prompts
