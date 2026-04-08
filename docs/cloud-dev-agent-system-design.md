# Cloud Dev Agent System Design

## Overview

This document describes a cloud-based developer agent that accepts a user requirement in natural language, converts it into a structured Markdown specification, generates boilerplate code, validates the output, and delivers the result on a newly created git branch.

The recommended operating model is:

- Prompt-driven at the user interface
- Spec-driven inside the execution pipeline

This hybrid model preserves a simple user experience while giving the platform a deterministic internal contract for planning, code generation, validation, and auditability.

## Goals

- Accept natural-language software requirements from a user
- Generate a canonical Markdown spec from the request
- Produce boilerplate code aligned to repository and stack conventions
- Create a dedicated git branch containing the generated output
- Provide validation feedback and execution artifacts

## Non-Goals

- Full autonomous product development beyond the agreed spec
- Arbitrary code edits without a normalized spec
- Direct prompt-to-code generation with no planning or validation layer

## Design Principle

The system should be prompt-driven only at intake. After the user request is interpreted, all downstream execution should be driven by a normalized Markdown spec file.

Why this approach works:

- Improves repeatability across similar requests
- Makes assumptions explicit before code generation
- Supports review and approval checkpoints
- Simplifies debugging when outputs are incorrect
- Creates an auditable artifact for each generated branch

## End-to-End Flow

1. A user submits a requirement through a UI or API.
2. The orchestrator sends the requirement to a requirement interpreter.
3. The interpreter extracts structured fields such as goal, stack, constraints, assumptions, and acceptance criteria.
4. The spec generator renders a canonical Markdown spec and stores it under `specs/`.
5. The planner combines the spec with repository context and available templates to create an implementation plan.
6. The code generator creates boilerplate files in an isolated workspace.
7. The validator runs linting, tests, type checks, build steps, and policy checks.
8. If validation passes, the git service creates a new branch and commits the generated changes.
9. The system returns the branch name, spec reference, validation results, and execution summary.

## Architecture Summary

The architecture is divided into six main layers:

1. Intake layer
2. Spec layer
3. Planning and generation layer
4. Validation layer
5. Git delivery layer
6. Artifact and observability layer

## Main Components

### 1. API or Chat UI

Responsible for collecting the user requirement and presenting progress, clarifications, validation status, and final branch output.

Responsibilities:

- Accept user requests
- Stream workflow status
- Support approvals when needed
- Display branch and validation results

### 2. Agent Orchestrator

The central workflow engine that coordinates the entire request lifecycle.

Responsibilities:

- Manage request state
- Invoke LLM and non-LLM services
- Control retries and repair loops
- Gate transitions between phases
- Persist execution metadata

### 3. Requirement Interpreter

An LLM-backed component that transforms a natural-language request into structured intent.

Structured output should include:

- User goal
- Tech stack
- Scope
- Constraints
- Assumptions
- Acceptance criteria
- Missing information or ambiguities

### 4. Spec Generator

Produces the Markdown spec that becomes the contract for execution.

Responsibilities:

- Normalize interpreted requirements
- Render a standard Markdown format
- Add machine-readable metadata
- Store the spec in a durable location

Recommended path:

- `specs/<request-id>.md`

### 5. Repo Context Service

Provides execution-time understanding of the target repository and supported generators.

Responsibilities:

- Read repository structure
- Discover templates and scaffolds
- Apply coding standards and naming rules
- Identify existing modules to avoid conflicts

### 6. Planner

Converts the spec and repository context into an actionable implementation plan.

Example outputs:

- Files and folders to create
- Dependencies to add
- Commands to run
- Validation steps to execute
- Expected git branch naming pattern

### 7. Code Generator or Scaffold Engine

Creates boilerplate code using templates first and LLM generation second.

Recommended policy:

- Prefer reusable templates for common stacks
- Use LLM generation to fill template gaps
- Keep generated changes constrained to the approved plan

### 8. Validator

Confirms the generated output is minimally healthy before branch delivery.

Validation stages:

- Formatting
- Linting
- Unit tests
- Type checks
- Build verification
- Policy and security checks

### 9. Git Service

Handles source control operations for the generated output.

Responsibilities:

- Create a branch for the request
- Stage generated changes
- Create a commit
- Optionally open a pull request

Recommended branch pattern:

- `feature/<spec-id>-<short-description>`

### 10. Artifact Store and Observability

Stores execution artifacts that allow inspection and debugging later.

Artifacts should include:

- Generated Markdown spec
- Planner output
- Validation report
- Logs and timestamps
- Branch name and commit SHA

## Markdown Spec Generation

The Markdown file is created immediately after requirement interpretation and before any implementation begins. It is the system's source of truth for all downstream work.

Suggested structure:

```md
---
spec_id: spec-2026-04-07-001
repo: cloud-dev-agent
stack: python-fastapi
mode: boilerplate
status: approved
---

# Feature Request

## User Goal
Create a cloud dev agent that generates boilerplate code from user requirements and outputs the result on a git branch.

## Scope
- Interpret requirement
- Generate Markdown spec
- Scaffold boilerplate code
- Validate output
- Create git branch and commit changes

## Constraints
- Must follow repository conventions
- Must keep generated changes scoped to the approved spec

## Assumptions
- Target repository exists
- Supported templates are available
- Git credentials are configured

## Acceptance Criteria
- Markdown spec is generated
- Boilerplate files are created
- Validation checks complete
- New git branch is created with committed output

## Implementation Plan
- Read repository context
- Select scaffold template
- Generate starter files
- Run validation
- Commit to generated branch

## Validation Plan
- lint
- test
- build
```

## Detailed Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as API / UI
    participant Orch as Agent Orchestrator
    participant Int as Requirement Interpreter
    participant Spec as Spec Generator
    participant Repo as Repo Context Service
    participant Plan as Planner
    participant Gen as Code Generator
    participant Val as Validator
    participant Git as Git Service

    User->>UI: Submit requirement
    UI->>Orch: Create generation request
    Orch->>Int: Interpret requirement
    Int-->>Orch: Structured requirement
    Orch->>Spec: Generate Markdown spec
    Spec-->>Orch: spec.md
    Orch->>Repo: Load repo context and templates
    Repo-->>Orch: Context package
    Orch->>Plan: Build implementation plan
    Plan-->>Orch: File and task plan
    Orch->>Gen: Generate boilerplate code
    Gen-->>Orch: Workspace changes
    Orch->>Val: Run checks
    Val-->>Orch: Validation result
    Orch->>Git: Create branch and commit output
    Git-->>Orch: Branch name and commit SHA
    Orch-->>UI: Return summary and branch details
```

## Detailed Component Diagram

```mermaid
flowchart TB
    U["User"] --> UI["Web UI / API"]
    UI --> ORCH["Agent Orchestrator"]

    ORCH --> RI["Requirement Interpreter (LLM)"]
    RI --> SG["Spec Generator"]
    SG --> MD["Markdown Spec Store<br/>specs/&lt;id&gt;.md"]

    ORCH --> RC["Repo Context Service"]
    RC --> REPO["Target Repository"]
    RC --> TMP["Template Catalog"]
    RC --> IDX["Codebase Index / Standards"]

    MD --> PL["Planner"]
    RC --> PL

    PL --> GEN["Code Generator / Scaffold Engine"]
    TMP --> GEN
    REPO --> GEN

    GEN --> WR["Isolated Workspace Manager"]
    WR --> OUT["Generated Files"]

    OUT --> VAL["Validator"]
    VAL --> LINT["Lint / Format"]
    VAL --> TEST["Tests / Build / Type Check"]
    VAL --> POL["Policy / Security Checks"]

    VAL --> DEC{"Validation Passed?"}
    DEC -- Yes --> GIT["Git Service"]
    DEC -- No --> FIX["Repair Loop / Feedback"]
    FIX --> PL

    GIT --> BR["Create Branch"]
    GIT --> COM["Commit Changes"]
    GIT --> PR["Optional Pull Request"]

    ORCH --> ART["Artifact Store<br/>logs, reports, metadata"]
    SG --> ART
    VAL --> ART
    GIT --> ART

    ORCH --> APPR["Approval Gateway"]
    APPR --> SG
    APPR --> GIT
```

## Data Contracts

### Input Contract

The minimum request payload should contain:

- User requirement text
- Target repository identifier
- Preferred stack or language if known
- Optional constraints such as framework, deployment target, or coding standards

### Internal Contract

The Markdown spec is the internal contract. Downstream services should not execute directly from the raw user prompt.

### Output Contract

The system should return:

- Spec identifier
- Spec file location
- Branch name
- Commit SHA
- Validation summary
- Any warnings or assumptions applied

## Control Model: Prompt-Driven vs Spec-Driven

This design is intentionally hybrid.

- Prompt-driven at intake because users naturally express requirements in free text
- Spec-driven in execution because code generation should be deterministic, reviewable, and auditable

The key rule is simple:

- Raw prompt is for interpretation
- Markdown spec is for execution

## Security and Operational Considerations

- Run each request in an isolated workspace
- Scope repository credentials tightly
- Log all tool executions and git operations
- Require approval for high-impact changes if needed
- Enforce guardrails around file write scope and branch naming

## MVP Recommendation

For a first production milestone, keep scope narrow:

- Support one repository per request
- Support a small set of opinionated templates
- Require spec generation for every request
- Run a minimal validation pipeline
- Always deliver output via a new git branch

## Future Enhancements

- Interactive clarification before spec approval
- PR auto-creation with generated summary
- Multi-file repair loops on failed validation
- Template marketplace for multiple stacks
- Policy engine for organization-specific standards
- Support for incremental changes to existing codebases

## Conclusion

The best architecture for this cloud dev agent is a prompt-to-spec-to-code pipeline. The user experience stays conversational, while the system itself remains spec-driven, controlled, and reliable. The Markdown spec is the anchor artifact that connects interpretation, planning, generation, validation, and git delivery into one coherent workflow.
