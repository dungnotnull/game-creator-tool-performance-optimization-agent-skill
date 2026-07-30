---
name: game-creator-tool-performance-optimization
description: Performance optimization analysis harness for game creator tools (Unity/Unreal/Godot editors). Use when user asks about editor performance, asset pipeline optimization, compile times, UI responsiveness, profiling bottlenecks, hardware tuning for large projects, or workflow optimization for game development. This skill applies evidence-backed engineering methods with academic citations and risk-disclosed recommendations.
version: 1.0.0
author: 972026 Skill Library
compatibility: Claude Code 1.0+, Claude.ai
tags: [game-development, performance-engineering, editor-optimization, asset-pipeline, profiling]
---

# Game Creator Tool Performance Optimization — Skill Registry

## Overview

This skill implements a **flexible, production-grade harness** for analyzing and optimizing performance of game creator tools (engine editors). It orchestrates specialized sub-agents through a chain-of-thought router, applies evidence-backed domain methods, and delivers risk-disclosed, fully-cited recommendations.

**Key Innovation:** Dynamic skill loading with chain-of-thought routing enables the system to adapt analysis paths based on project context, available data, and user constraints — not rigid sequential execution.

---

## Skill Architecture

### Component Hierarchy

```
game-creator-tool-performance-optimization (Main Harness)
│
├─ [Chain-of-Thought Router] → Dynamic path selection based on context
│   ├─ Path A: Large project (>100GB assets) → sub-core-analysis + sub-hardware-specialist
│   ├─ Path B: Editor UI issues → sub-ui-specialist + sub-profiling-guide
│   ├─ Path C: Asset pipeline bottleneck → sub-pipeline-optimizer + sub-caching-strategist
│   └─ Path D: General optimization → standard sequential flow
│
├─ [Sub-Skill Registry] — Dynamic skill loader with dependency resolution
│   ├─ sub-gather-requirements (always executed first)
│   ├─ sub-evidence-collector (data fetching layer)
│   ├─ sub-core-analysis (domain analysis engine)
│   │   ├─ sub-profiling-guide (conditional)
│   │   ├─ sub-hardware-specialist (conditional)
│   │   ├─ sub-pipeline-optimizer (conditional)
│   │   └─ sub-ui-specialist (conditional)
│   ├─ sub-knowledge-updater (academic evidence layer)
│   └─ sub-advisor (synthesis & recommendation engine)
│
├─ [Hooks System] — Lifecycle & event emission
│   ├─ pre-analysis: validation, context setup
│   ├─ post-evidence: data quality checks
│   ├─ post-analysis: result validation
│   ├─ pre-synthesis: evidence completeness check
│   └─ post-synthesis: final quality gate
│
└─ [Quality Gate Engine] — Multi-level validation
    ├─ Universal gates (U1-U6): evidence, disclosure, language
    ├─ Domain gates (G1-G4): profiling, organization, hardware, pipeline
    └─ Auto-fix with retry logic (max 2 retries per gate)
```

### Skill Registration Format

Each sub-skill registers with a JSON manifest:

```json
{
  "skill_id": "sub-profiling-guide",
  "name": "Profiling Guide Specialist",
  "version": "1.0.0",
  "triggers": ["profiling", "bottleneck", "identify slow operations", "where is the slowness"],
  "dependencies": [],
  "output_schema": "references/schemas/profiling-output.json",
  "execution_mode": "conditional",
  "token_budget": 8000,
  "quality_gates": ["G1"]
}
```

---

## Skill Resolution & Execution

### 1. Skill Discovery

Skills are discovered from `/skills` directory and `/references/skills/registry.json`. The loader validates:
- YAML frontmatter completeness
- Schema compliance
- Dependency satisfiability
- Token budget feasibility

### 2. Chain-of-Thought Routing

Before execution, the router analyzes context:

```python
def route_analysis(context):
    """
    Determines optimal analysis path based on project context.
    Returns: list of skill_ids to execute in order
    """
    if context.project_size_gb > 100:
        return PathA  # Large project optimization
    elif "ui" in context.user_complaint.lower():
        return PathB  # UI responsiveness
    elif "asset" in context.user_complaint.lower():
        return PathC  # Asset pipeline
    else:
        return PathD  # General optimization
```

### 3. Skill Execution Flow

```
User Input → Language Detection → Router → Path Selection → Sequential Execution → Quality Gates → Output
```

**Execution Protocol:**
1. **Load** skill manifest and validate dependencies
2. **Initialize** context with user inputs and system state
3. **Execute** skill with allocated token budget
4. **Invoke** post-execution hooks
5. **Validate** against quality gates
6. **Retry** with auto-fix on failure (max 2)
7. **Return** standardized output

### 4. Graceful Degradation

If a skill fails or times out:
- **Level 1:** Skip optional skill, flag limitation
- **Level 2:** Use cached previous result
- **Level 3:** Fallback to knowledge base
- **Level 4:** Emit explicit limitation and continue

---

## Hooks System

### Lifecycle Hooks

Each hook emits structured events:

```typescript
interface HookEvent {
  hook_name: string;
  timestamp: ISO8601;
  skill_id: string;
  event_type: "pre" | "post" | "error";
  data: Record<string, unknown>;
  metadata: {
    token_usage: number;
    duration_ms: number;
    success: boolean;
  };
}
```

**Available Hooks:**

| Hook | Purpose | Event Data |
|------|---------|------------|
| `pre-analysis` | Validate inputs, setup context | `{inputs, language, constraints}` |
| `post-evidence` | Data quality check | `{sources_count, freshness_score, coverage}` |
| `post-analysis` | Validate domain results | `{metrics, bottlenecks_identified, confidence}` |
| `pre-synthesis` | Evidence completeness | `{citations_count, tier_distribution, gaps}` |
| `post-synthesis` | Final quality gate | `{gates_passed, limitations, verdict}` |

### Hook Implementation Example

```python
# references/hooks/pre_analysis_hook.py
def pre_analysis_hook(event: HookEvent) -> HookEvent:
    """Validates analysis prerequisites and enriches context."""
    validation = validate_inputs(event.data.get("inputs", {}))
    if not validation.is_valid:
        return HookEvent(
            hook_name="pre-analysis",
            timestamp=datetime.now().isoformat(),
            skill_id=event.skill_id,
            event_type="error",
            data={"errors": validation.errors},
            metadata={"success": False}
        )

    enriched_context = enrich_context(event.data)
    return event.model_copy(data=enriched_context, metadata={"success": True})
```

---

## Tools System

### Tool Definition Schema

```json
{
  "$schema": "references/schemas/tool-definition.json",
  "tool_id": "profiling-analyzer",
  "name": "Profiling Data Analyzer",
  "description": "Analyzes profiling traces to identify bottlenecks",
  "version": "1.0.0",
  "input_schema": {
    "type": "object",
    "properties": {
      "trace_data": {"type": "string"},
      "trace_format": {"enum": ["unity", "unreal", "custom"]},
      "analysis_depth": {"enum": ["quick", "standard", "deep"]}
    },
    "required": ["trace_data", "trace_format"]
  },
  "output_schema": "references/schemas/profiling-output.json",
  "execution_handler": "scripts/tools/profiling_analyzer.py",
  "timeout_ms": 30000,
  "retry_policy": {
    "max_retries": 2,
    "backoff_ms": 1000
  }
}
```

### Tool Execution

```python
class ToolExecutor:
    def execute(self, tool_id: str, inputs: dict) -> dict:
        tool = self.registry.get(tool_id)
        validated = self.validate_inputs(inputs, tool.input_schema)
        result = self.call_handler(tool.execution_handler, validated)
        return self.validate_output(result, tool.output_schema)
```

---

## Input/Output Schemas

### Standard Input Schema

All skills accept input conforming to:

```json
{
  "$schema": "references/schemas/skill-input.json",
  "type": "object",
  "properties": {
    "user_query": {"type": "string"},
    "language": {"enum": ["en", "vi"]},
    "context": {
      "type": "object",
      "properties": {
        "project_size_gb": {"type": "number"},
        "editor_type": {"enum": ["unity", "unreal", "godot", "custom"]},
        "hardware": {
          "cpu_cores": {"type": "number"},
          "ram_gb": {"type": "number"},
          "storage_type": {"enum": ["ssd", "nvme", "hdd"]}
        }
      }
    },
    "constraints": {
      "budget_limit": {"type": "string"},
      "timeframe": {"type": "string"},
      "target_audience": {"type": "string"}
    }
  },
  "required": ["user_query", "language"]
}
```

### Standard Output Schema

All skills produce output conforming to:

```json
{
  "$schema": "references/schemas/skill-output.json",
  "type": "object",
  "properties": {
    "skill_id": {"type": "string"},
    "timestamp": {"type": "string", "format": "date-time"},
    "success": {"type": "boolean"},
    "data": {"type": "object"},
    "metadata": {
      "token_usage": {"type": "number"},
      "duration_ms": {"type": "number"},
      "quality_gates_passed": {"type": "array", "items": {"type": "string"}},
      "limitations": {"type": "array", "items": {"type": "string"}}
    }
  },
  "required": ["skill_id", "timestamp", "success"]
}
```

---

## Quality Gate Engine

### Gate Definition

```json
{
  "gate_id": "U1",
  "name": "Minimum Evidence Requirement",
  "check": "output.data.citations.length >= 3 && output.data.citations.any(c => c.tier <= 2)",
  "severity": "error",
  "auto_fix": "append_citations_from_knowledge_base",
  "max_retries": 2
}
```

### Gate Execution Flow

```
For each gate in quality_gates:
    if not gate.check(output):
        if gate.auto_fix:
            output = gate.auto_fix(output)
            retry_count += 1
            if retry_count <= gate.max_retries:
                continue
        emit_limitation(gate.gate_id)
        if gate.severity == "error":
            output.success = False
```

---

## Configuration Management

Configuration is loaded from `/config` with type-safe validation:

```typescript
// config/skill-config.ts
export interface SkillConfig {
  name: string;
  version: string;
  llm: {
    model: string;
    temperature: number;
    max_tokens: number;
    timeout_ms: number;
  };
  performance: {
    enable_cache: boolean;
    cache_ttl_seconds: number;
    max_concurrent_skills: number;
  };
  quality: {
    strict_mode: boolean;
    auto_fix_enabled: boolean;
    max_retries_per_gate: number;
  };
  logging: {
    level: "debug" | "info" | "warn" | "error";
    structured: boolean;
    include_tokens: boolean;
  };
}
```

Environment variables override config file values:
- `LLM_MODEL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`
- `PERF_CACHE_ENABLED`, `PERF_CACHE_TTL`
- `QUALITY_STRICT_MODE`, `QUALITY_AUTO_FIX`

---

## Context Window Management

### Token Allocation Strategy

```
Total Budget: 100,000 tokens
├─ System Prompt: 5,000 (5%)
├─ Skill Chain: 20,000 (20%)
│   ├─ sub-gather-requirements: 2,000
│   ├─ sub-evidence-collector: 4,000
│   ├─ sub-core-analysis (+ conditional): 8,000
│   ├─ sub-knowledge-updater: 3,000
│   └─ sub-advisor: 3,000
├─ Quality Gates: 5,000 (5%)
├─ Output Generation: 30,000 (30%)
└─ User Buffer: 40,000 (40%)
```

### Smart Truncation

```python
def truncate_context(context, budget):
    """Intelligently truncates context to fit budget while preserving critical info."""
    if estimate_tokens(context) <= budget:
        return context

    priority_order = [
        "user_query",          # Highest priority
        "domain_critical_data", # Core analysis
        "citations",           # Evidence
        "metadata",            # Lowest priority
    ]
    result = {}
    remaining = budget

    for section in priority_order:
        if section in context:
            tokens = estimate_tokens(context[section])
            if tokens <= remaining:
                result[section] = context[section]
                remaining -= tokens
            else:
                result[section] = truncate_section(context[section], remaining)
                break

    return result
```

---

## Error Handling & Logging

### Error Categories

| Category | Handling | Retry? | Fallback |
|----------|----------|--------|----------|
| `TimeoutError` | Log, skip optional skill | Yes (2x) | Cached result |
| `ValidationError` | Emit limitation, continue | No | Knowledge base |
| `SourceUnavailable` | Try alternate source | Yes (3x) | Aggregate source |
| `TokenBudgetExceeded` | Truncate context, retry | Yes (1x) | Simplified analysis |
| `SkillExecutionError` | Log degradation level | No | Limitation flag |

### Structured Logging

```json
{
  "timestamp": "2026-07-15T10:30:00Z",
  "level": "info",
  "skill_id": "sub-core-analysis",
  "event": "skill_execution_start",
  "data": {
    "user_query": "...",
    "token_budget": 8000,
    "context": {...}
  },
  "metadata": {
    "session_id": "uuid",
    "correlation_id": "uuid"
  }
}
```

---

## Extending the Skill System

### Adding a New Sub-Skill

1. Create skill file: `/skills/sub-my-specialist.md`
2. Add to registry: `/references/skills/registry.json`
3. Define schema: `/references/schemas/my-specialist-output.json`
4. Implement handler: `/scripts/tools/my_specialist.py` (if needed)
5. Register hooks: `/references/hooks/my_specialist_hooks.py`
6. Add to routing table in main harness

### Registering a New Tool

1. Define tool schema in `/references/schemas/tool-definition.json`
2. Implement execution handler in `/scripts/tools/`
3. Add to tools registry in `/config/tools-registry.json`
4. Document usage in `/SKILL.md`

---

## Version History

- **1.0.0** (2026-07-15): Initial production release with flexible architecture, hooks system, and chain-of-thought routing
