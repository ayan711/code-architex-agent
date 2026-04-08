# Future Roadmap

## Vision

The target architecture is a hybrid multi-agent system with a central orchestrator and specialized role agents. The system should remain spec-driven, with the Markdown spec acting as the execution contract, while allowing high-value stages to be delegated to separate reasoning agents.

Target operating model:

- Orchestrator-led workflow
- Specialized agents for requirement analysis, planning, generation, validation, and review
- Deterministic execution for file operations, validation commands, and git delivery
- Multi-language support over time

## Target Architecture

```mermaid
flowchart TB
    U["User / API / CLI"] --> CO["Control Orchestrator"]

    CO --> RA["Requirement Agent"]
    RA -->|LLM| NR["Normalized Requirement"]

    NR --> SA["Spec Agent"]
    SA -->|LLM optional| MS["Markdown Spec"]

    CO --> PA["Planning Agent"]
    PA -->|LLM| TG["Task Graph / Plan"]

    CO --> PY["Python Scaffold Agent"]
    CO --> JS["Future JS Agent"]
    CO --> GO["Future Go Agent"]

    TG --> PY
    TG --> JS
    TG --> GO

    PY --> WS["Workspace / Generated Files"]
    JS --> WS
    GO --> WS

    CO --> VA["Validation Agent"]
    WS --> VA
    VA -->|LLM optional| RR["Repair Suggestions / Retry Loop"]

    CO --> RV["Review Agent"]
    RV -->|LLM| AC["Acceptance Review"]

    CO --> DA["Delivery Agent"]
    WS --> DA
    MS --> DA
    DA --> GIT["Git Branch / Commit / PR"]

    CO --> OBS["Trace / Logs / Artifacts"]
```

## What The LLM Should Do In The Future

The LLM should be used where reasoning, interpretation, or synthesis adds value.

### Requirement Agent

Use the LLM to:

- extract user intent
- infer app type and features
- identify dependencies
- generate assumptions and acceptance criteria

### Spec Agent

Use the LLM optionally to:

- refine the Markdown spec
- expand implementation notes
- improve acceptance criteria wording

### Planning Agent

Use the LLM to:

- decompose the spec into file-level tasks
- select templates
- determine dependency and module structure

### Code Generation Agents

Use the LLM together with templates to:

- generate scaffold files
- adapt boilerplate to feature needs
- create framework-specific starter code

### Validation Agent

Use the LLM optionally to:

- analyze test, lint, or build failures
- propose repairs
- guide retry decisions

### Review Agent

Use the LLM to:

- compare generated output against the acceptance criteria
- identify missing scope
- create a delivery summary

## What Should Stay Deterministic

These responsibilities should remain mostly non-LLM:

- file writes
- filesystem operations
- running tests, lint, and build commands
- policy checks
- branch creation
- commits and pull requests
- artifact persistence

## Roadmap Phases

### Phase 1: Strengthen The Current Core

- improve Python scaffolding by app type
- add richer validation commands
- improve spec quality and plan detail
- keep one orchestrator and explicit role contracts

### Phase 2: Hybrid Delegation

- split requirement analysis into its own agent
- split planning into its own agent
- split validation and repair into a dedicated agent
- keep code generation local until contracts stabilize

### Phase 3: Multi-Agent Code Generation

- create specialized generators for Python, Node.js, and Go
- support independent task handoffs from planning to generators
- add review and acceptance-check agents

### Phase 4: Production Delivery Workflow

- add PR creation
- add execution dashboards and artifact inspection
- support approval gates before delivery
- support repo conventions and policy packs per organization

## Suggested Next Steps

1. Make Python generation framework-aware so FastAPI requests scaffold real API projects.
2. Add validation that runs actual Python tests and lint commands.
3. Expand the planner so it produces richer task graphs instead of a fixed file list.
4. Add a repair loop after failed validation.
5. Promote `planner` and `validator` into the first real delegated agents.

## References

- [System design doc](/Users/ayan711/Documents/New project/docs/cloud-dev-agent-system-design.md)
- [Current architecture](/Users/ayan711/Documents/New project/docs/current-architecture.md)
- [README](/Users/ayan711/Documents/New project/README.md)
