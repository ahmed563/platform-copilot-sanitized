# Sanitized Platform Copilot Sample

This is a small standalone Python sample extracted and simplified from a larger AI operations codebase.

It demonstrates a backend copilot flow that:

- validates incoming request payloads with Pydantic
- builds a structured planning prompt
- selects an LLM planner client with provider fallback
- logs planner/runtime behavior
- falls back safely if planning fails
- dispatches the turn to a bounded skill handler

## Structure

```text
samples/platform-copilot-sanitized/
├── copilot_sample/
│   ├── dispatcher.py
│   ├── llm_service.py
│   ├── prompt_builder.py
│   ├── schemas.py
│   ├── tracing.py
│   └── workflow.py
├── tests/
│   ├── test_llm_service.py
│   ├── test_schemas.py
│   └── test_workflow.py
└── pyproject.toml
```

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Test paths

- `tests/test_workflow.py`
- `tests/test_llm_service.py`
- `tests/test_schemas.py`

## Exact test command

```bash
python3 -m pytest tests/test_workflow.py tests/test_llm_service.py tests/test_schemas.py
```

## What this sample shows

### Personally written / original sample files

- `copilot_sample/workflow.py`
- `copilot_sample/llm_service.py`
- `copilot_sample/prompt_builder.py`
- `copilot_sample/schemas.py`
- `copilot_sample/tracing.py`
- `copilot_sample/dispatcher.py`
- `tests/test_workflow.py`
- `tests/test_llm_service.py`
- `tests/test_schemas.py`

### Logging

- `copilot_sample/workflow.py`
  - planner fallback warnings
  - planner downgrade protection info logs
- `copilot_sample/llm_service.py`
  - provider fallback warnings
  - provider selection info logs

### Error handling

- `copilot_sample/workflow.py`
  - catches planner exceptions and continues with deterministic fallback
- `copilot_sample/llm_service.py`
  - falls back to the default planner when the optional Claude client cannot be created

### Validation

- `copilot_sample/schemas.py`
  - request/response contracts
  - minimum message length
  - strict enum-like values with `Literal`
- `tests/test_schemas.py`
  - verifies contract stability and invalid input rejection

## Sanitization notes

- No production credentials
- No customer data
- No external service calls in tests
- Company and project details reduced to generic placeholders
