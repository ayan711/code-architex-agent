# Current Architecture

## Overview

The current Cloud Dev Agent is a spec-driven, single-process system with modular internal roles. It is not a true multi-agent runtime yet, but its components are separated behind explicit contracts so they can later be delegated to specialized agents.

Current execution model:

- Single orchestrator
- Sequential pipeline stages
- Optional LLM-backed requirement interpretation
- Deterministic spec writing, planning, generation, validation, and git delivery

## Current Flow

```mermaid
flowchart LR
    U["User / CLI"] --> O["CloudDevAgent Orchestrator"]

    O --> RA["Requirement Analyst"]
    RA -->|LLM optional here| NR["Normalized Requirement"]

    NR --> SA["Spec Author"]
    SA --> MS["Markdown Spec"]

    O --> PL["Planner"]
    PL --> GE["Python Generator"]
    GE --> GP["Generated Project"]

    O --> VA["Validator"]
    O --> DE["Delivery Coordinator"]
    DE --> GIT["Git Service"]
    GIT --> BR["Branch / Commit"]

    O --> TR["Execution Trace"]
```

## What The LLM Does Today

The LLM is used only in requirement interpretation.

If Gemini or OpenAI is configured, the interpreter converts the raw user prompt into structured JSON with fields such as:

- title
- summary
- app type
- features
- dependencies
- assumptions
- acceptance criteria

That structured result becomes the `NormalizedRequirement`, which then drives the rest of the system.

The LLM does not currently:

- write the Markdown spec directly
- generate the implementation plan
- generate code files
- validate code
- create branches or commits

## Current Components

### Orchestrator

Coordinates the entire request lifecycle through explicit stages:

- `requirement_analyst`
- `spec_author`
- `planner`
- `generator`
- `validator`
- `delivery`

### Requirement Analyst

Interprets the natural-language prompt using one of three modes:

- `rule-based`
- `gemini`
- `openai`

### Spec Author

Builds a Markdown spec from the normalized requirement and writes it under `specs/`.

### Planner

Converts the spec into a deterministic implementation plan for the supported Python scaffold.

### Generator

Creates a Python starter project under `generated/`.

### Validator

Checks that the expected generated files exist.

### Delivery Coordinator

Handles optional branch creation and optional commit creation through git.

## Current Strengths

- clear prompt-to-spec-to-code flow
- stable contracts between stages
- optional LLM support with deterministic fallback
- execution trace for observability
- easy to test locally

## Current Limitations

- only Python is supported
- generated output is still generic starter code
- no iterative repair loop yet
- no true parallel or delegated agents
- validation is still shallow

## Current Roadmap

### Near-Term

- specialize Python scaffolding by app type such as CLI, API service, or worker
- generate better dependency-aware boilerplate from interpreted features
- expand validation to run tests, linting, and build checks
- improve spec richness and acceptance criteria generation

### Mid-Term

- add repair loops after validation failures
- support more frameworks inside Python such as FastAPI and Flask
- add artifact summaries and richer execution trace output

### Long-Term

- promote selected pipeline stages into independent agents
- support additional languages such as Node.js and Go
- add PR creation and review summaries

## References

- [System design doc](/Users/ayan711/Documents/New project/docs/cloud-dev-agent-system-design.md)
- [README](/Users/ayan711/Documents/New project/README.md)
