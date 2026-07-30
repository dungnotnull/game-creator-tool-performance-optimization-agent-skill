# System Architecture Diagrams

## Skill Harness Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    User Input Layer                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Language Detection                            │
│  Vietnamese/English detection → Output language selection      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Chain-of-Thought Router                             │
│  Analyze context → Select optimal analysis path                 │
│  • Large Project (>100GB)                                       │
│  • UI Issues                                                    │
│  • Asset Pipeline                                               │
│  • General Optimization                                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Skill Execution Engine                          │
├─────────────────────────────────────────────────────────────────┤
│  Hook System              │  Tool Executor                      │
│  • Pre-Analysis           │  • Profiling Analyzer                │
│  • Post-Evidence          │  • Knowledge Query                   │
│  • Post-Analysis         │  • Hardware Analyzer                 │
│  • Pre-Synthesis         │  • Web Fetcher                       │
│  • Post-Synthesis        │                                     │
├─────────────────────────────────────────────────────────────────┤
│                    Skill Chain Execution                         │
│  Requirements → Evidence → Analysis → Knowledge → Advisor       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Quality Gate Engine                             │
│  Universal Gates (U1-U6)  +  Domain Gates (G1-G4)               │
│  • Evidence hierarchy     │  • Profiling completed               │
│  • Disclosure             │  • Organization addressed            │
│  • Language match         │  • Hardware tuned                    │
│  • Template compliance    │  • Pipeline optimized                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Graceful Degradation                          │
│  Level 0: Full analysis                                         │
│  Level 1: Some sources failed                                   │
│  Level 2: Knowledge base only                                   │
│  Level 3: Missing critical data                                  │
│  Level 4: All sources failed                                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Output Generation                            │
│  Structured report with all sections populated                   │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Architecture

```
                    ┌──────────────┐
                    │   User       │
                    │   Query      │
                    └──────┬───────┘
                           │
                ┌──────────▼───────────┐
                │  Language Detection  │
                └──────────┬───────────┘
                           │
                ┌──────────▼───────────┐
                │   Router Logic       │
                │ (Path Selection)     │
                └──────────┬───────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
    │ Path A  │      │ Path B  │      │ Path C  │
    │(Project)│      │  (UI)   │      │(Pipeline)│
    └────┬────┘      └────┬────┘      └────┬────┘
         │                 │                 │
         └─────────────────┼─────────────────┘
                           │
                ┌──────────▼───────────┐
                │  Skill Orchestration │
                │  (Sequential Chain)  │
                └──────────┬───────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
    │  Hooks  │      │  Tools  │      │  Skills │
    └────┬────┘      └────┬────┘      └────┬────┘
         │                 │                 │
         └─────────────────┼─────────────────┘
                           │
                ┌──────────▼───────────┐
                │  Quality Validation   │
                │  (Gate Enforcement)   │
                └──────────┬───────────┘
                           │
                ┌──────────▼───────────┐
                │  Report Generation   │
                │  (Template Fill)     │
                └──────────┬───────────┘
                           │
                ┌──────────▼───────────┐
                │    Final Output      │
                │   (Delivered to     │
                │    User)             │
                └──────────────────────┘
```

## Component Interaction Map

```
┌─────────────────────────────────────────────────────────────────┐
│                         Main Harness                             │
└─────────────────────────────────────────────────────────────────┘
         │              │              │              │
    ┌────▼────┐    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
    │ Registry │    │ Router  │   │ Executor │   │  Gates  │
    └────┬────┘    └────┬────┘   └────┬────┘   └────┬────┘
         │              │              │              │
         └──────────────┼──────────────┼──────────────┘
                        │              │
                ┌───────▼──────┐  ┌───▼────────┐
                │ Hook Manager │  │ Tool Manager│
                └───────┬──────┘  └───┬────────┘
                        │              │
                ┌───────▼──────┐  ┌───▼────────┐
                │ Hook System  │  │ Tool System │
                │(Life Cycle)  │  │(Execution)  │
                └───────────────┘  └─────────────┘
```

## Error Handling Flow

```
                    ┌──────────────┐
                    │ Skill Execution │
                    └──────┬───────┘
                           │
                ┌──────────▼───────────┐
                │   Error Detected?    │
                └──────────┬───────────┘
                    ┌───────┴───────┐
                    │               │
                 Yes               No
                    │               │
                    ▼               │
            ┌──────────────┐       │
            │ Error Type?  │       │
            └──────┬───────┘       │
         ┌─────────┼─────────┐     │
    Timeout│ Validation│Handler │     │
         ┌─┴──┐    ┌─┴──┐   ┌─┴──┐  │
         │    │    │    │   │    │  │
         ▼    ▼    ▼    ▼   ▼    ▼  ▼
    ┌────────────────────────────┐ │
    │  Retry with Backoff         │ │
    │  (Max 2-3 attempts)         │ │
    └─────────────┬──────────────┘ │
                  │                │
         ┌────────┴────────┐       │
         │                 │       │
      Success           Failure    │
         │                 │       │
         │            ┌────▼────┐  │
         │            │Fallback │  │
         │            │Strategy  │  │
         │            └────┬────┘  │
         │                 │       │
         │            ┌────▼────┐  │
         │            │ Cache   │  │
         │            └────┬────┘  │
         │                 │       │
         │            ┌────▼────┐  │
         │            │ KB Query│  │
         │            └────┬────┘  │
         │                 │       │
         │            ┌────▼────┐  │
         │            │Limit Flag│ │
         │            └────┬────┘  │
         └─────────────────┼───────┘
                           │
                    ┌──────▼───────┐
                    │ Emit Limitation│
                    │ (if Level>0)  │
                    └──────┬────────┘
                           │
                    ┌──────▼───────┐
                    │ Continue /   │
                    │ Stop based on│
                    │ severity      │
                    └───────────────┘
```

## Configuration Management

```
┌─────────────────────────────────────────────────────────────────┐
│                    Configuration Layer                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐   │
│  │            Environment Variables                         │   │
│  │  LLM_MODEL, PERF_CACHE, QUALITY_STRICT, LOG_LEVEL       │   │
│  └────────────────────┬───────────────────────────────────┘   │
│                       │ (overrides)                            │
│                       ▼                                        │
│  ┌────────────────────────────────────────────────────────┐   │
│  │         skill-config.json (File Config)                │   │
│  │         llm, performance, quality, logging            │   │
│  └────────────────────┬───────────────────────────────────┘   │
│                       │ (defaults)                             │
│                       ▼                                        │
│  ┌────────────────────────────────────────────────────────┐   │
│  │              ConfigManager (Runtime)                    │   │
│  │         Validation, Type Safety, Access                │   │
│  └────────────────────┬───────────────────────────────────┘   │
│                       │                                        │
│  ┌────────────────────┼───────────────────────────────────┐   │
│  │                      │                                   │   │
│  ▼                      ▼                                   ▼   │
│ ┌────────┐          ┌────────┐        ┌──────────┐           │
│ │ LLM    │          │Perf    │        │ Quality  │           │
│ │ Config │          │ Config │        │ Config   │           │
│ └────────┘          └────────┘        └──────────┘           │
└─────────────────────────────────────────────────────────────────┘
```
