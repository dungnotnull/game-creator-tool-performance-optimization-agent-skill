# game-creator-tool-performance-optimization

**Performance Optimization for Game Creator Tools (Editors/Engines)**

[![Claude Skill](https://img.shields.io/badge/Claude-Skill-blue)](https://claude.ai/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

A professional-grade Claude Code harness for **Game-Tool Editor Performance Engineering** — gathers real-time
authoritative data, applies recognized domain methods, integrates academic
research, and delivers evidence-backed, risk-disclosed outputs.

## Features
- Real-time data aggregation from authoritative Game-Tool Editor Performance Engineering sources
- Systematic domain analysis methods
- Academic research integration with auto-updating knowledge base
- Risk/limitation-disclosed outputs with scenario coverage
- Self-improving knowledge pipeline (weekly crawl)

## Installation
```bash
pip install -r requirements.txt
```
Install skill files to `~/.claude/skills/` or use via project CLAUDE.md.

## Usage
```bash
/game-creator-tool-performance-optimization [your query]
```

## Architecture
Harness flow: requirements → evidence → core analysis → knowledge → synthesis → quality gate.
See `PROJECT-detail.md` for the full architecture diagram.

## Quality Gates
Universal gates U1–U6 plus domain gates defined in `skills/main.md`.

## Data Sources
- Engine editor docs (Unity, Unreal, Godot)
- UI/rendering optimization refs
- Asset import pipeline refs
- Profiling tools (RenderDoc, Tracy)
- Workstation hardware refs
- Large-project/perforce refs

## Testing
```bash
python tools/test_knowledge_updater.py
python tools/run_test_scenarios.py --all
```

## Knowledge Base
`SECOND-KNOWLEDGE-BRAIN.md` is auto-updated weekly via `tools/knowledge_updater.py`.

## Roadmap
- [x] Phase 0: Architecture
- [x] Phase 1: Core sub-skills
- [x] Phase 2: Main harness + gates
- [x] Phase 3: Knowledge pipeline
- [x] Phase 4: Testing
- [x] Phase 5: Integration & polish

## License
MIT — see LICENSE.

## Citation
```bibtex
@software{game-creator-tool-performance-optimization,
  title = {game-creator-tool-performance-optimization: Performance Optimization for Game Creator Tools (Editors/Engines)},
  year = {2026},
  version = {1.0.0}
}
```


## Why This Skill

Game-Tool Editor Performance Engineering practitioners face fragmented data, inconsistent methodology, and tools
that do not self-improve. This skill unifies authoritative real-time data, recognized
domain methods, and a continuously-updated academic knowledge base into one
evidence-backed, risk-disclosed workflow.

## Roadmap

- [x] Phase 0: Architecture
- [x] Phase 1: Core sub-skills (5)
- [x] Phase 2: Main harness + gates
- [x] Phase 3: Knowledge pipeline
- [x] Phase 4: Testing
- [x] Phase 5: Integration & polish â€” PRODUCTION READY v1.0.0
