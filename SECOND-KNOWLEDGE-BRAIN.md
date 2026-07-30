# SECOND-KNOWLEDGE-BRAIN.md — Skill 277: game-creator-tool-performance-optimization

> **Living Knowledge Base** — updated by `tools/knowledge_updater.py` on a weekly
> schedule. All entries date-stamped; new entries appended at the bottom.
> Evidence hierarchy: Systematic Review > Meta-Analysis > Guideline/RCT > Cohort > Expert Consensus > News.

---

## 1. Core Concepts & Frameworks

### 1.1 Game-Tool Editor Performance Engineering — Foundational Methods

### 1.1 Profiling
Tracy/RenderDoc/editor profiler; identify import/compile/UI redraw/render bottlenecks.
### 1.2 Organization
Asset import settings, dependency graph, sub-scene/modular, addressables/assets, avoid load-all; VCS (Perforce LFS).
### 1.3 Hardware
RAM (large projects 32-64GB), NVMe for imports/compile, CPU cores, GPU for editor render; network/LFS.
### 1.4 Import/compile/UI
Parallel import, cached imports, compression, incremental compile, domain reload disable, UI redraw reduction, asset bundles.

Knowledge categories covered:
- Editor performance (asset import, compile, UI)
- Large-project organization (assets, scenes, dependencies)
- Profiling & bottleneck identification
- Hardware (CPU/RAM/SSD/GPU) tuning
- Render/asset compression in editor
- Workflow automation & caching

### 1.2 Evidence Hierarchy (this domain)
- **Tier 1**: Systematic review / meta-analysis / official standard (ISO, IAWA, CITES, FSC, WHO, UNESCO…)
- **Tier 2**: Peer-reviewed academic paper / RCT
- **Tier 3**: Industry report / professional association guideline
- **Tier 4**: News / blog / vendor material

---

## 2. Key Research Papers & Standards

| Title | Authors | Year | Venue | DOI/URL | Tier |
|------|---------|------|-------|---------|------|
| Does gamification work? | Hamari et al. | 2014 | Comput. Hum. Behav. | 10.1016/j.chb.2014.03.006 | 2 |
| Large-scale game development | Petrillo et al. | 2007 | Empir. Softw. Eng. | 10.1007/s10664-007-9038-2 | 2 |
| Game engine performance | Lewis & Jacobson | 2002 | IEEE Comput. Graph. Appl. | 10.1109/38.978437? | 2 |
| Build system performance | Macho et al. | 2016 | J. Syst. Softw. | 10.1016/j.jss.2016.04.019? | 2 |

Authoritative sources registered:
- IEEE Transactions on Visualization & Computer Graphics
- IEEE Transactions on Software Engineering
- Empirical Software Engineering — Springer
- Computers & Graphics — Elsevier
- Journal of Systems and Software — Elsevier
- Proceedings of CHI PLAY (ACM)

---

## 3. State-of-the-Art Methods & Tools

State of the art: incremental/parallel build, asset caches, addressables, editor profiler integration, ML bottleneck prediction, cloud build farms. Crawl targets: IEEE TVCG, IEEE TSE, Empir. Softw. Eng., Comput. Graph.

---

## 4. Authoritative Data Sources

### 4.1 Domain authoritative sources
- Engine editor docs (Unity, Unreal, Godot)
- UI/rendering optimization refs
- Asset import pipeline refs
- Profiling tools (RenderDoc, Tracy)
- Workstation hardware refs
- Large-project/perforce refs

### 4.2 Academic & research sources
- IEEE Transactions on Visualization & Computer Graphics
- IEEE Transactions on Software Engineering
- Empirical Software Engineering — Springer
- Computers & Graphics — Elsevier
- Journal of Systems and Software — Elsevier
- Proceedings of CHI PLAY (ACM)

---

## 5. Analytical Frameworks

Knowledge categories covered:
- Editor performance (asset import, compile, UI)
- Large-project organization (assets, scenes, dependencies)
- Profiling & bottleneck identification
- Hardware (CPU/RAM/SSD/GPU) tuning
- Render/asset compression in editor
- Workflow automation & caching

Cross-reference the sub-skill workflows in `skills/*.md` for the domain methods applied at each step. The fixed bookends (requirements â†’ evidence â†’ knowledge â†’ synthesis â†’ quality gate) are mandatory; the core analysis sub-skills implement the domain-specific methods.

---

## 6. Self-Update Protocol

- **Crawl pipeline:** `tools/knowledge_updater.py`
- **Schedule:** weekly academic (Mondays 08:00) + daily news (07:00); documented in `CLAUDE.md`
- **Dedup:** SHA256 of DOI/URL (case/whitespace-insensitive)
- **Scoring:** composite 0â€“10 = recency(0.4) + keyword_relevance(0.4) + citation_count(0.2)
- **Crawl targets:** ArXiv categories []; Semantic Scholar keyword clusters; RSS feeds []
- **Gap-fill:** sub-knowledge-updater flags missing values as crawl queries
- **Append rule:** new entries appended under Section 7 with date stamp + relevance score

---

## 7. Knowledge Update Log

_(Appended automatically by the crawl pipeline. Baseline seeded with the references in Section 2.)_
