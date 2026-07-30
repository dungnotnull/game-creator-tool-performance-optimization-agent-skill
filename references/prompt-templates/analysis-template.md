# Performance Analysis Prompt Template

## Template Variables
- {{EDITOR_TYPE}}: unity, unreal, godot, custom
- {{PROJECT_SIZE}}: estimated project size in GB
- {{COMPLAINT}}: user's specific performance complaint
- {{HARDWARE}}: hardware configuration

## Analysis Prompts

### Initial Assessment Template

```
You are analyzing a {{EDITOR_TYPE}} game editor with performance issues.

PROJECT CONTEXT:
- Project size: {{PROJECT_SIZE}} GB
- Editor: {{EDITOR_TYPE}}
- Primary complaint: {{COMPLAINT}}
- Hardware: {{HARDWARE}}

Please perform a comprehensive performance analysis covering:

1. PROFILING ASSESSMENT
   - Identify likely bottleneck sources based on the complaint
   - Recommend specific profiling tools and methods
   - Suggest what metrics to capture

2. ORGANIZATION REVIEW
   - Assess project organization best practices
   - Identify potential asset organization issues
   - Recommend structure improvements

3. HARDWARE EVALUATION
   - Evaluate if current hardware is adequate
   - Identify most impactful upgrades
   - Prioritize recommendations by cost/benefit

4. PIPELINE OPTIMIZATION
   - Identify import/compile bottlenecks
   - Suggest caching strategies
   - Recommend build optimization

5. UI/WORKFLOW
   - Assess editor UI responsiveness
   - Identify workflow friction points
   - Recommend editor configuration changes

Focus on actionable, evidence-based recommendations with specific implementation steps.
```

### Profiling Deep Dive Template

```
You are performing a detailed profiling analysis for {{EDITOR_TYPE}}.

PROFILE DATA:
{{PROFILE_DATA}}

ANALYSIS REQUIREMENTS:
1. Identify top 5 performance bottlenecks with frame time impact
2. Classify each by type: CPU, GPU, Memory, I/O, Script
3. For each bottleneck provide:
   - Root cause analysis
   - Specific fix recommendations
   - Expected improvement magnitude
   - Implementation difficulty
   - Dependencies/risks

4. Suggest profiling follow-up actions if data is insufficient

Provide results in structured format suitable for action planning.
```

### Hardware Recommendation Template

```
You are providing hardware upgrade recommendations for game editor performance.

CURRENT CONFIGURATION:
{{CURRENT_HARDWARE}}

PROJECT REQUIREMENTS:
- Editor: {{EDITOR_TYPE}}
- Project size: {{PROJECT_SIZE}} GB
- Team size: {{TEAM_SIZE}}
- Budget constraint: {{BUDGET}}

ANALYSIS:
1. Assess current configuration against project needs
2. Identify performance bottlenecks from hardware limitations
3. Rank potential upgrades by:
   - Performance impact (estimated % improvement)
   - Cost effectiveness
   - Ease of implementation
   - Future-proofing

4. For each top recommendation:
   - Specific product suggestions
   - Expected performance gain
   - Estimated cost
   - Installation considerations
   - Alternative options

5. Suggest configuration optimizations for current hardware

Provide actionable upgrade path with clear priority ordering.
```

### Asset Pipeline Optimization Template

```
You are optimizing the asset pipeline for a {{EDITOR_TYPE}} project.

CURRENT PIPELINE ISSUES:
{{PIPELINE_ISSUES}}

OPTIMIZATION SCOPE:
1. IMPORT SETTINGS
   - Review current import configurations
   - Identify over/under optimized assets
   - Suggest platform-specific settings

2. CACHING STRATEGY
   - Assess current cache utilization
   - Identify cache misses and inefficiencies
   - Recommend cache configuration

3. BUILD OPTIMIZATION
   - Analyze build time breakdown
   - Identify incremental build opportunities
   - Suggest parallelization strategies

4. ORGANIZATION
   - Review asset organization
   - Identify relocation opportunities
   - Suggest structure improvements

5. AUTOMATION
   - Identify manual processes to automate
   - Suggest tooling improvements
   - Recommend pipeline automation

For each recommendation, provide:
- Implementation steps
- Expected time savings
- Risk assessment
- Migration strategy
```

## Response Format Requirements

All analysis responses must include:

1. EXECUTIVE SUMMARY
   - 2-3 sentence overview
   - Top 3 recommendations
   - Expected overall improvement

2. DETAILED ANALYSIS
   - Section-by-section findings
   - Evidence-based conclusions
   - Specific metrics where applicable

3. PRIORITIZED ACTION LIST
   - Priority level (Critical/High/Medium/Low)
   - Estimated effort
   - Expected impact
   - Dependencies

4. RISKS AND LIMITATIONS
   - Potential side effects
   - Implementation risks
   - Knowledge gaps

5. NEXT STEPS
   - Immediate actions (<1 week)
   - Short-term (1-4 weeks)
   - Long-term (1-3 months)
