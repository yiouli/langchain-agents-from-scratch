# Entry Point & Execution Flow

## How to run

The application is a Python library consumed directly. No server process is required. After installing the package (`uv sync` or `pip install -e .`), import and call the compiled LangGraph graph object.

Required environment variables (`.env` file at project root):

```
OPENAI_API_KEY=<your_openai_api_key>
LANGSMITH_API_KEY=<optional, for tracing>
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=interrupt-workshop
```

## Entry point

- **File**: `src/email_assistant/email_assistant.py`
- **Type**: Standalone function / LangGraph compiled graph
- **Framework**: LangGraph (`StateGraph`)

The compiled graph object `email_assistant` is the user-facing entry point:

```python
from email_assistant.email_assistant import email_assistant

result = email_assistant.invoke({"email_input": {...}})
```

## User-facing endpoints / interface

### Primary interface — `email_assistant.invoke()`

- **Input format**: Dict with key `email_input` whose value is a dict:
  ```python
  {
      "author": "Alice Smith <alice@example.com>",
      "to": "Lance Martin <lance@company.com>",
      "subject": "Quick question about X",
      "email_thread": "Hi Lance, ..."
  }
  ```
- **Output format**: LangGraph state dict containing:
  - `classification_decision`: `"ignore"` | `"notify"` | `"respond"`
  - `messages`: list of LangChain message objects — includes the user message, all AI tool calls, and tool responses
  - `email_input`: the original input dict

### Execution flow

1. **`triage_router`** node: receives `email_input`, formats system + user prompt, calls LLM with structured output (`RouterSchema`), returns a `Command` directing graph to `response_agent` (respond), `END` (ignore/notify).
2. **`response_agent`** sub-graph (`llm_call` → `environment` loop):
   - **`llm_call`**: calls LLM with agent system prompt + tools bound; LLM returns tool calls.
   - **`environment` (tool_node)**: executes each tool call. Tools available: `write_email`, `schedule_meeting`, `check_calendar_availability`, `triage_email`, `Question`, `Done`.
   - Loop continues until LLM calls `Done`, at which point the graph reaches `END`.

The tools (`write_email`, `schedule_meeting`, `check_calendar_availability`) are stubs that return formatted strings — they do not interact with real email or calendar services.

## Environment requirements

| Variable            | Purpose                | Required? | Default   |
| ------------------- | ---------------------- | --------- | --------- |
| `OPENAI_API_KEY`    | LLM calls (GPT-4.1)    | **Yes**   | None      |
| `LANGSMITH_API_KEY` | LangSmith tracing      | No        | None      |
| `LANGSMITH_TRACING` | Enable tracing         | No        | `false`   |
| `LANGSMITH_PROJECT` | LangSmith project name | No        | `default` |
