# Cloud Dev Agent

Cloud Dev Agent is a spec-driven scaffolding system for turning a user requirement into a Markdown spec, a generated starter project, and a git branch. The current implementation is intentionally narrow and supports Python boilerplate generation first.

## Current Scope

- Interpret a raw requirement into a normalized Python request
- Generate a Markdown spec under `specs/`
- Produce a starter Python application under `generated/`
- Optionally create a git branch and commit the generated output

## Natural Language Processing

The current workflow is spec-driven internally. A natural-language requirement is first interpreted into a structured `NormalizedRequirement`, then everything else runs from that structure.

Interpreter modes:

- `auto`: try Gemini, then OpenAI, then deterministic parsing
- `gemini`: require Gemini for natural-language interpretation
- `openai`: require OpenAI for natural-language interpretation
- `rule-based`: skip the LLM and use heuristics only

Gemini and OpenAI both use structured JSON output so the system can turn a free-text request into fields like app type, features, dependencies, assumptions, and acceptance criteria before rendering the Markdown spec.

## Quick Start

```bash
python3 -m cloud_dev_agent "Build a Python CLI to process invoices" --repo-name invoice-agent
```

To also create a branch and commit the generated files:

```bash
python3 -m cloud_dev_agent "Build a Python CLI to process invoices" --repo-name invoice-agent --create-branch --commit
```

To force Gemini for natural-language interpretation:

```bash
export GEMINI_API_KEY=your_key_here
python3 -m cloud_dev_agent \
  "Build a FastAPI service with JWT auth and Docker support" \
  --repo-name auth-service \
  --llm-provider gemini \
  --gemini-model gemini-2.0-flash
```

To force OpenAI for natural-language interpretation:

```bash
export OPENAI_API_KEY=your_key_here
python3 -m cloud_dev_agent \
  "Build a FastAPI service with JWT auth and Docker support" \
  --repo-name auth-service \
  --llm-provider openai \
  --openai-model gpt-4o-mini
```

## Run The Agent

1. Make sure you are in the repo root:

```bash
cd "/Users/ayan711/Documents/New project"
```

2. Check Python:

```bash
python3 --version
```

3. Run tests:

```bash
python3 -m unittest discover -s tests -v
```

4. Run the agent in rule-based mode:

```bash
python3 -m cloud_dev_agent \
  "Build a Python worker that processes queue jobs" \
  --repo-name worker-agent \
  --llm-provider rule-based
```

5. Run the agent in auto mode:

```bash
python3 -m cloud_dev_agent \
  "Build a FastAPI service with JWT auth and Docker support" \
  --repo-name auth-service \
  --llm-provider auto
```

6. If you want the agent to create a branch and commit generated output:

```bash
python3 -m cloud_dev_agent \
  "Build a FastAPI service with JWT auth and Docker support" \
  --repo-name auth-service \
  --llm-provider auto \
  --create-branch \
  --commit
```

Outputs:

- Markdown specs are written to `specs/`
- generated project scaffolds are written to `generated/`
- the CLI prints the spec path, project path, branch name, and optional commit SHA

## Repo Layout

- `src/cloud_dev_agent/` contains the implementation
- `specs/` stores generated Markdown specs
- `generated/` stores scaffolded output projects
- `tests/` contains the current unit test suite
