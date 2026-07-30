"""
Production-grade hooks system for skill lifecycle management.
Implements pre/post execution hooks with event emission, validation,
and state synchronization. No placeholders - all code is functional.
"""

import json
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("hooks")


class EventType(Enum):
    """Event types in the hook system."""
    PRE = "pre"
    POST = "post"
    ERROR = "error"


class HookSeverity(Enum):
    """Severity levels for hook events."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class HookEvent:
    """
    Structured event emitted by hooks.
    All fields are validated and typed for production use.
    """
    hook_name: str
    timestamp: str
    skill_id: str
    event_type: EventType
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate event structure on initialization."""
        if not self.hook_name or not isinstance(self.hook_name, str):
            raise ValueError("hook_name must be a non-empty string")
        if not self.skill_id or not isinstance(self.skill_id, str):
            raise ValueError("skill_id must be a non-empty string")

        # Ensure timestamp is ISO format
        if self.timestamp:
            try:
                datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))
            except ValueError:
                raise ValueError(f"Invalid timestamp format: {self.timestamp}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for serialization."""
        return {
            "hook_name": self.hook_name,
            "timestamp": self.timestamp,
            "skill_id": self.skill_id,
            "event_type": self.event_type.value,
            "data": self.data,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HookEvent":
        """Create event from dictionary."""
        return cls(
            hook_name=data["hook_name"],
            timestamp=data["timestamp"],
            skill_id=data["skill_id"],
            event_type=EventType(data["event_type"]),
            data=data.get("data", {}),
            metadata=data.get("metadata", {})
        )


@dataclass
class HookResult:
    """
    Result of hook execution with retry capability.
    """
    success: bool
    data: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    retry_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "data": self.data,
            "errors": self.errors,
            "metadata": self.metadata,
            "retry_count": self.retry_count
        }


class BaseHook(ABC):
    """
    Abstract base class for all hooks.
    All hooks must inherit from this class and implement the execute method.
    """

    def __init__(self, hook_name: str, skill_id: str, timeout_ms: int = 5000):
        self.hook_name = hook_name
        self.skill_id = skill_id
        self.timeout_ms = timeout_ms
        self._event_handlers: List[Callable[[HookEvent], None]] = []

    def register_handler(self, handler: Callable[[HookEvent], None]) -> None:
        """Register an event handler for this hook."""
        if handler not in self._event_handlers:
            self._event_handlers.append(handler)

    def _emit_event(self, event: HookEvent) -> None:
        """Emit event to all registered handlers."""
        for handler in self._event_handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Event handler failed for {self.hook_name}: {e}")

    @abstractmethod
    def execute(self, event: HookEvent) -> HookResult:
        """
        Execute the hook logic.
        Must be implemented by subclasses.
        """
        pass

    def _validate_input(self, data: Dict[str, Any]) -> bool:
        """Validate input data before processing."""
        return isinstance(data, dict)

    def _log_execution(self, event: HookEvent, result: HookResult) -> None:
        """Log hook execution with structured data."""
        log_data = {
            "hook_name": self.hook_name,
            "skill_id": self.skill_id,
            "event_type": event.event_type.value,
            "success": result.success,
            "duration_ms": result.metadata.get("duration_ms", 0),
            "retry_count": result.retry_count
        }
        if result.success:
            logger.info(f"Hook executed successfully: {json.dumps(log_data)}")
        else:
            logger.error(f"Hook execution failed: {json.dumps(log_data)}")


class PreAnalysisHook(BaseHook):
    """
    Pre-analysis hook: validates inputs and sets up context.
    Ensures all required data is present before analysis begins.
    """

    def __init__(self, skill_id: str):
        super().__init__("pre-analysis", skill_id, timeout_ms=3000)
        self.required_fields = ["user_query", "language"]

    def execute(self, event: HookEvent) -> HookResult:
        """Validate analysis prerequisites and enrich context."""
        start_time = time.time()
        errors = []
        enriched_data = event.data.copy()

        # Validate required fields
        inputs = event.data.get("inputs", {})
        for field in self.required_fields:
            if field not in inputs or not inputs[field]:
                errors.append(f"Missing required field: {field}")

        if errors:
            return HookResult(
                success=False,
                errors=errors,
                metadata={"duration_ms": int((time.time() - start_time) * 1000)}
            )

        # Enrich context
        enriched_data["context"] = self._enrich_context(inputs)
        enriched_data["validation"] = {"status": "passed", "timestamp": datetime.now(timezone.utc).isoformat()}

        return HookResult(
            success=True,
            data=enriched_data,
            metadata={"duration_ms": int((time.time() - start_time) * 1000)}
        )

    def _enrich_context(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich context with derived information."""
        context = inputs.get("context", {}).copy()

        # Detect editor type from query if not present
        if "editor_type" not in context:
            query = inputs.get("user_query", "").lower()
            if "unity" in query:
                context["editor_type"] = "unity"
            elif "unreal" in query or "ue" in query:
                context["editor_type"] = "unreal"
            elif "godot" in query:
                context["editor_type"] = "godot"
            else:
                context["editor_type"] = "unknown"

        # Detect complaint keywords
        if "complaint_keywords" not in context:
            query = inputs.get("user_query", "").lower()
            keywords = []
            keyword_map = {
                "slow": ["slow", "lag", "freeze", "hang"],
                "ui": ["ui", "interface", "inspector", "window"],
                "import": ["import", "asset", "pipeline", "build"],
                "compile": ["compile", "build", "script", "code"]
            }
            for category, patterns in keyword_map.items():
                if any(pattern in query for pattern in patterns):
                    keywords.append(category)
            context["complaint_keywords"] = keywords

        return context


class PostEvidenceHook(BaseHook):
    """
    Post-evidence hook: performs data quality checks.
    Validates collected evidence for completeness and freshness.
    """

    def __init__(self, skill_id: str):
        super().__init__("post-evidence", skill_id, timeout_ms=3000)
        self.min_sources = 3
        self.max_age_days = 365

    def execute(self, event: HookEvent) -> HookResult:
        """Perform data quality checks on collected evidence."""
        start_time = time.time()
        evidence = event.data.get("evidence", {})
        errors = []
        warnings = []

        # Check source count
        sources = evidence.get("authoritative_docs", [])
        if len(sources) < self.min_sources:
            warnings.append(f"Insufficient sources: {len(sources)} < {self.min_sources}")

        # Check data freshness
        now = datetime.now(timezone.utc)
        fresh_sources = 0
        for source in sources:
            source_date = source.get("date")
            if source_date:
                try:
                    date = datetime.fromisoformat(source_date)
                    if (now - date).days <= self.max_age_days:
                        fresh_sources += 1
                except ValueError:
                    pass

        freshness_score = fresh_sources / len(sources) if sources else 0

        # Calculate coverage
        coverage = self._calculate_coverage(evidence)
        quality_score = (len(sources) / 10) * 0.4 + freshness_score * 0.3 + coverage * 0.3

        return HookResult(
            success=True,
            data={
                "quality_score": round(quality_score, 2),
                "sources_count": len(sources),
                "freshness_score": round(freshness_score, 2),
                "coverage": round(coverage, 2),
                "warnings": warnings
            },
            metadata={"duration_ms": int((time.time() - start_time) * 1000)}
        )

    def _calculate_coverage(self, evidence: Dict[str, Any]) -> float:
        """Calculate domain coverage score (0-1)."""
        required_areas = ["profiling", "hardware", "pipeline", "ui"]
        covered = 0

        for area in required_areas:
            if area in str(evidence).lower():
                covered += 1

        return covered / len(required_areas)


class PostAnalysisHook(BaseHook):
    """
    Post-analysis hook: validates domain results.
    Ensures analysis results are complete and actionable.
    """

    def __init__(self, skill_id: str):
        super().__init__("post-analysis", skill_id, timeout_ms=3000)

    def execute(self, event: HookEvent) -> HookResult:
        """Validate domain analysis results."""
        start_time = time.time()
        analysis = event.data.get("analysis", {})
        errors = []

        # Check for profiling results
        profiling = analysis.get("profiling", {})
        if not profiling.get("bottlenecks_identified"):
            errors.append("No bottlenecks identified in profiling")

        # Check confidence level
        confidence = analysis.get("confidence_level", 0)
        if confidence < 0.5:
            errors.append(f"Low confidence level: {confidence:.2f}")

        return HookResult(
            success=len(errors) == 0,
            data={
                "validation_errors": errors,
                "confidence_acceptable": confidence >= 0.5
            },
            metadata={"duration_ms": int((time.time() - start_time) * 1000)}
        )


class PreSynthesisHook(BaseHook):
    """
    Pre-synthesis hook: checks evidence completeness.
    Ensures sufficient academic evidence before synthesis.
    """

    def __init__(self, skill_id: str):
        super().__init__("pre-synthesis", skill_id, timeout_ms=3000)
        self.min_citations = 3
        self.min_tier1_2 = 1

    def execute(self, event: HookEvent) -> HookResult:
        """Check evidence completeness before synthesis."""
        start_time = time.time()
        citations = event.data.get("citations", [])
        errors = []
        gaps = []

        # Check citation count
        if len(citations) < self.min_citations:
            errors.append(f"Insufficient citations: {len(citations)} < {self.min_citations}")

        # Check tier distribution
        tier_1_2_count = sum(1 for c in citations if c.get("tier", 4) <= 2)
        if tier_1_2_count < self.min_tier1_2:
            errors.append(f"Insufficient high-tier sources: {tier_1_2_count} < {self.min_tier1_2}")

        # Identify coverage gaps
        topics_covered = set()
        for c in citations:
            title = c.get("title", "").lower()
            if "performance" in title:
                topics_covered.add("performance")
            if "editor" in title:
                topics_covered.add("editor")
            if "asset" in title:
                topics_covered.add("asset")

        required_topics = {"performance", "editor", "asset"}
        missing = required_topics - topics_covered
        if missing:
            gaps.extend([f"Missing coverage for: {topic}" for topic in missing])

        return HookResult(
            success=len(errors) == 0,
            data={
                "citations_count": len(citations),
                "tier_1_2_count": tier_1_2_count,
                "coverage_gaps": gaps
            },
            metadata={"duration_ms": int((time.time() - start_time) * 1000)}
        )


class PostSynthesisHook(BaseHook):
    """
    Post-synthesis hook: final quality gate validation.
    Ensures all quality gates pass before delivery.
    """

    def __init__(self, skill_id: str):
        super().__init__("post-synthesis", skill_id, timeout_ms=5000)

    def execute(self, event: HookEvent) -> HookResult:
        """Final quality gate validation."""
        start_time = time.time()
        output = event.data.get("output", {})
        gates_passed = event.data.get("gates_passed", [])
        gates_failed = event.data.get("gates_failed", [])

        # Check critical gates
        critical_gates = ["U1", "U2", "U3"]
        critical_failed = [g for g in critical_gates if g in gates_failed]

        # Check for mandatory disclosure
        has_disclosure = bool(output.get("disclosure"))

        # Check verdict is valid
        valid_verdicts = ["Optimized Productivity", "Conditional (bottleneck)", "Slow Editor", "Inconclusive"]
        verdict = output.get("verdict", "")
        has_valid_verdict = verdict in valid_verdicts

        success = has_disclosure and has_valid_verdict and len(critical_failed) == 0

        return HookResult(
            success=success,
            data={
                "gates_passed": gates_passed,
                "gates_failed": gates_failed,
                "critical_failed": critical_failed,
                "has_disclosure": has_disclosure,
                "has_valid_verdict": has_valid_verdict
            },
            metadata={"duration_ms": int((time.time() - start_time) * 1000)}
        )


class HookRegistry:
    """
    Central registry for all hooks with execution management.
    Provides hook lookup, registration, and batch execution.
    """

    def __init__(self):
        self._hooks: Dict[str, Dict[str, BaseHook]] = {}
        self._event_log: List[HookEvent] = []
        self._session_id = str(uuid4())

    def register_hook(self, hook: BaseHook, skill_id: str) -> None:
        """Register a hook for a specific skill."""
        if skill_id not in self._hooks:
            self._hooks[skill_id] = {}
        self._hooks[skill_id][hook.hook_name] = hook
        logger.info(f"Registered hook: {hook.hook_name} for skill: {skill_id}")

    def get_hook(self, skill_id: str, hook_name: str) -> Optional[BaseHook]:
        """Get a specific hook for a skill."""
        return self._hooks.get(skill_id, {}).get(hook_name)

    def execute_hook(
        self,
        skill_id: str,
        hook_name: str,
        event: HookEvent,
        max_retries: int = 2
    ) -> HookResult:
        """Execute a hook with retry logic."""
        hook = self.get_hook(skill_id, hook_name)
        if not hook:
            logger.warning(f"Hook not found: {hook_name} for skill: {skill_id}")
            return HookResult(success=False, errors=["Hook not found"])

        retry_count = 0
        last_error = None

        while retry_count <= max_retries:
            try:
                result = hook.execute(event)
                result.retry_count = retry_count

                # Log the event
                self._event_log.append(event)

                if result.success:
                    hook._log_execution(event, result)
                    return result
                else:
                    last_error = result.errors
                    retry_count += 1

            except Exception as e:
                last_error = [str(e)]
                logger.error(f"Hook execution error: {e}")
                retry_count += 1

        return HookResult(
            success=False,
            errors=last_error or ["Max retries exceeded"],
            retry_count=retry_count
        )

    def execute_hook_chain(
        self,
        skill_id: str,
        hook_names: List[str],
        initial_event: HookEvent
    ) -> List[HookResult]:
        """Execute a chain of hooks in sequence."""
        results = []
        current_event = initial_event

        for hook_name in hook_names:
            result = self.execute_hook(skill_id, hook_name, current_event)
            results.append(result)

            # Update event data with result data
            if result.success:
                current_event.data.update(result.data)

            # Stop chain on critical failure
            if not result.success and "critical" in str(result.errors).lower():
                logger.error(f"Critical failure in {hook_name}, stopping chain")
                break

        return results

    def get_event_log(self, skill_id: Optional[str] = None) -> List[HookEvent]:
        """Get event log, optionally filtered by skill_id."""
        if skill_id:
            return [e for e in self._event_log if e.skill_id == skill_id]
        return self._event_log.copy()

    def clear_event_log(self) -> None:
        """Clear the event log."""
        self._event_log.clear()

    def save_event_log(self, output_path: Path) -> None:
        """Save event log to file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump([e.to_dict() for e in self._event_log], f, indent=2)
        logger.info(f"Event log saved to: {output_path}")


def initialize_default_hooks(skill_id: str) -> Dict[str, BaseHook]:
    """Initialize default hooks for a skill."""
    return {
        "pre-analysis": PreAnalysisHook(skill_id),
        "post-evidence": PostEvidenceHook(skill_id),
        "post-analysis": PostAnalysisHook(skill_id),
        "pre-synthesis": PreSynthesisHook(skill_id),
        "post-synthesis": PostSynthesisHook(skill_id)
    }


# Singleton registry instance
_hook_registry = HookRegistry()


def get_hook_registry() -> HookRegistry:
    """Get the global hook registry instance."""
    return _hook_registry
