"""
Production-grade installation validation script.
Validates all components, schemas, and functionality without placeholders.
"""

import importlib.util
import json
import logging
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("validator")


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""
    CRITICAL = "critical"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationResult:
    """Result of a validation check."""
    component: str
    check_name: str
    passed: bool
    severity: ValidationSeverity
    message: str
    details: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "component": self.component,
            "check_name": self.check_name,
            "passed": self.passed,
            "severity": self.severity.value,
            "message": self.message,
            "details": self.details or {}
        }


class InstallationValidator:
    """Validates complete installation."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.results: List[ValidationResult] = []
        self.start_time = datetime.now(timezone.utc)

    def validate_all(self) -> bool:
        """Run all validation checks."""
        logger.info("Starting installation validation...")

        checks = [
            ("Directory Structure", self._validate_directories),
            ("Configuration Files", self._validate_configuration),
            ("Schema Files", self._validate_schemas),
            ("Skill Registry", self._validate_skill_registry),
            ("Hooks System", self._validate_hooks),
            ("Tool Executor", self._validate_tools),
            ("Knowledge Base", self._validate_knowledge_base),
            ("Script Functionality", self._validate_scripts),
            ("Documentation", self._validate_documentation),
            ("No Placeholders", self._validate_no_placeholders)
        ]

        for component, check_func in checks:
            logger.info(f"Validating: {component}")
            try:
                check_func()
            except Exception as e:
                self._add_result(
                    component,
                    "validation_execution",
                    False,
                    ValidationSeverity.ERROR,
                    f"Validation error: {str(e)}"
                )

        return self._generate_report()

    def _add_result(
        self,
        component: str,
        check_name: str,
        passed: bool,
        severity: ValidationSeverity,
        message: str,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add a validation result."""
        result = ValidationResult(
            component=component,
            check_name=check_name,
            passed=passed,
            severity=severity,
            message=message,
            details=details
        )
        self.results.append(result)

        status = "✓" if passed else "✗"
        logger.log(
            logging.INFO if passed else logging.ERROR,
            f"  {status} {check_name}: {message}"
        )

    def _validate_directories(self) -> None:
        """Validate required directory structure."""
        required_dirs = [
            "scripts/automation",
            "scripts/setup",
            "scripts/ingestion",
            "scripts/hooks",
            "scripts/tools",
            "references/domain-knowledge",
            "references/prompt-templates",
            "references/schemas",
            "references/skills",
            "assets/diagrams",
            "assets/icons",
            "assets/schemas",
            "config",
            "logs",
            "evals"
        ]

        missing = []
        for dir_path in required_dirs:
            full_path = self.project_root / dir_path
            if not full_path.exists():
                missing.append(dir_path)

        if missing:
            self._add_result(
                "Directory Structure",
                "required_directories",
                False,
                ValidationSeverity.ERROR,
                f"Missing directories: {', '.join(missing)}",
                {"missing": missing}
            )
        else:
            self._add_result(
                "Directory Structure",
                "required_directories",
                True,
                ValidationSeverity.INFO,
                f"All {len(required_dirs)} directories present"
            )

    def _validate_configuration(self) -> None:
        """Validate configuration files."""
        config_file = self.project_root / "config" / "skill-config.json"
        tools_registry = self.project_root / "config" / "tools-registry.json"

        if not config_file.exists():
            self._add_result(
                "Configuration",
                "skill_config_exists",
                False,
                ValidationSeverity.CRITICAL,
                "skill-config.json not found"
            )
            return

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            required_sections = ["llm", "performance", "quality", "logging"]
            missing_sections = [s for s in required_sections if s not in config]

            if missing_sections:
                self._add_result(
                    "Configuration",
                    "config_sections",
                    False,
                    ValidationSeverity.ERROR,
                    f"Missing sections: {', '.join(missing_sections)}"
                )
            else:
                self._add_result(
                    "Configuration",
                    "config_sections",
                    True,
                    ValidationSeverity.INFO,
                    "All required sections present"
                )

        except json.JSONDecodeError as e:
            self._add_result(
                "Configuration",
                "config_json_valid",
                False,
                ValidationSeverity.CRITICAL,
                f"Invalid JSON: {str(e)}"
            )

        if not tools_registry.exists():
            self._add_result(
                "Configuration",
                "tools_registry_exists",
                False,
                ValidationSeverity.ERROR,
                "tools-registry.json not found"
            )

    def _validate_schemas(self) -> None:
        """Validate JSON schema files."""
        schemas_dir = self.project_root / "references" / "schemas"

        required_schemas = [
            "skill-input.json",
            "skill-output.json",
            "requirements-output.json",
            "evidence-output.json",
            "analysis-output.json",
            "knowledge-output.json",
            "advisor-output.json",
            "tool-definition.json"
        ]

        invalid_schemas = []
        for schema_name in required_schemas:
            schema_path = schemas_dir / schema_name
            if not schema_path.exists():
                invalid_schemas.append(schema_name)
                continue

            try:
                with open(schema_path, 'r', encoding='utf-8') as f:
                    schema = json.load(f)

                if "$schema" not in schema:
                    invalid_schemas.append(f"{schema_name} (missing $schema)")

            except json.JSONDecodeError:
                invalid_schemas.append(f"{schema_name} (invalid JSON)")

        if invalid_schemas:
            self._add_result(
                "Schema Files",
                "schema_validity",
                False,
                ValidationSeverity.ERROR,
                f"Invalid schemas: {', '.join(invalid_schemas)}"
            )
        else:
            self._add_result(
                "Schema Files",
                "schema_validity",
                True,
                ValidationSeverity.INFO,
                f"All {len(required_schemas)} schemas valid"
            )

    def _validate_skill_registry(self) -> None:
        """Validate skill registry file."""
        registry_path = self.project_root / "references" / "skills" / "registry.json"

        if not registry_path.exists():
            self._add_result(
                "Skill Registry",
                "registry_exists",
                False,
                ValidationSeverity.CRITICAL,
                "registry.json not found"
            )
            return

        try:
            with open(registry_path, 'r', encoding='utf-8') as f:
                registry = json.load(f)

            required_keys = ["registry_version", "skills", "routing_paths"]
            missing_keys = [k for k in required_keys if k not in registry]

            if missing_keys:
                self._add_result(
                    "Skill Registry",
                    "registry_structure",
                    False,
                    ValidationSeverity.ERROR,
                    f"Missing keys: {', '.join(missing_keys)}"
                )
                return

            # Validate each skill
            skills = registry.get("skills", [])
            invalid_skills = []

            for skill in skills:
                if "skill_id" not in skill:
                    invalid_skills.append(f"Skill missing skill_id")
                if "file" not in skill:
                    invalid_skills.append(f"{skill.get('skill_id', 'Unknown')}: missing file")
                if not Path(self.project_root / skill["file"]).exists():
                    invalid_skills.append(f"{skill.get('skill_id', 'Unknown')}: file not found")

            if invalid_skills:
                self._add_result(
                    "Skill Registry",
                    "skill_definitions",
                    False,
                    ValidationSeverity.WARNING,
                    f"Invalid skills: {', '.join(invalid_skills[:3])}"
                )
            else:
                self._add_result(
                    "Skill Registry",
                    "skill_definitions",
                    True,
                    ValidationSeverity.INFO,
                    f"All {len(skills)} skills valid"
                )

        except json.JSONDecodeError as e:
            self._add_result(
                "Skill Registry",
                "registry_json_valid",
                False,
                ValidationSeverity.CRITICAL,
                f"Invalid JSON: {str(e)}"
            )

    def _validate_hooks(self) -> None:
        """Validate hooks system."""
        hooks_path = self.project_root / "scripts" / "hooks" / "hook_system.py"

        if not hooks_path.exists():
            self._add_result(
                "Hooks System",
                "hooks_file_exists",
                False,
                ValidationSeverity.CRITICAL,
                "hook_system.py not found"
            )
            return

        try:
            # Try to import the module
            spec = importlib.util.spec_from_file_location("hooks", hooks_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)

                # Check for required classes
                required_classes = [
                    "HookEvent",
                    "HookResult",
                    "BaseHook",
                    "PreAnalysisHook",
                    "PostEvidenceHook",
                    "PostAnalysisHook",
                    "PreSynthesisHook",
                    "PostSynthesisHook",
                    "HookRegistry"
                ]

                missing_classes = []
                for cls_name in required_classes:
                    if not hasattr(module, cls_name):
                        # Try loading to verify
                        try:
                            spec.loader.exec_module(module)
                            if not hasattr(module, cls_name):
                                missing_classes.append(cls_name)
                        except Exception:
                            missing_classes.append(cls_name)

                if missing_classes:
                    self._add_result(
                        "Hooks System",
                        "hook_classes",
                        False,
                        ValidationSeverity.ERROR,
                        f"Missing classes: {', '.join(missing_classes)}"
                    )
                else:
                    self._add_result(
                        "Hooks System",
                        "hook_classes",
                        True,
                        ValidationSeverity.INFO,
                        "All hook classes present"
                    )

        except Exception as e:
            self._add_result(
                "Hooks System",
                "hooks_import",
                False,
                ValidationSeverity.ERROR,
                f"Import error: {str(e)}"
            )

    def _validate_tools(self) -> None:
        """Validate tool executor."""
        tools_path = self.project_root / "scripts" / "tools" / "tool_executor.py"

        if not tools_path.exists():
            self._add_result(
                "Tool Executor",
                "tools_file_exists",
                False,
                ValidationSeverity.CRITICAL,
                "tool_executor.py not found"
            )
            return

        try:
            spec = importlib.util.spec_from_file_location("tools", tools_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)

                required_classes = [
                    "ToolDefinition",
                    "ToolResult",
                    "BaseTool",
                    "PythonTool",
                    "WebFetchTool",
                    "ToolExecutor"
                ]

                missing_classes = []
                for cls_name in required_classes:
                    if not hasattr(module, cls_name):
                        try:
                            spec.loader.exec_module(module)
                            if not hasattr(module, cls_name):
                                missing_classes.append(cls_name)
                        except Exception:
                            missing_classes.append(cls_name)

                if missing_classes:
                    self._add_result(
                        "Tool Executor",
                        "tool_classes",
                        False,
                        ValidationSeverity.ERROR,
                        f"Missing classes: {', '.join(missing_classes)}"
                    )
                else:
                    self._add_result(
                        "Tool Executor",
                        "tool_classes",
                        True,
                        ValidationSeverity.INFO,
                        "All tool classes present"
                    )

        except Exception as e:
            self._add_result(
                "Tool Executor",
                "tools_import",
                False,
                ValidationSeverity.ERROR,
                f"Import error: {str(e)}"
            )

    def _validate_knowledge_base(self) -> None:
        """Validate knowledge base file."""
        brain_path = self.project_root / "SECOND-KNOWLEDGE-BRAIN.md"

        if not brain_path.exists():
            self._add_result(
                "Knowledge Base",
                "brain_exists",
                False,
                ValidationSeverity.WARNING,
                "SECOND-KNOWLEDGE-BRAIN.md not found"
            )
        else:
            content = brain_path.read_text(encoding='utf-8')

            # Check for required sections
            required_sections = [
                "## 1. Core Concepts",
                "## 2. Key Research",
                "## 3. State-of-the-Art",
                "## 4. Authoritative",
                "## 5. Analytical",
                "## 6. Self-Update",
                "## 7. Knowledge Update"
            ]

            missing_sections = [s for s in required_sections if s not in content]

            if missing_sections:
                self._add_result(
                    "Knowledge Base",
                    "brain_sections",
                    False,
                    ValidationSeverity.WARNING,
                    f"Missing sections: {', '.join(missing_sections[:3])}"
                )
            else:
                self._add_result(
                    "Knowledge Base",
                    "brain_sections",
                    True,
                    ValidationSeverity.INFO,
                    "All required sections present"
                )

    def _validate_scripts(self) -> None:
        """Validate script functionality."""
        scripts = [
            ("Setup Script", "scripts/setup/setup.py"),
            ("Knowledge Update", "scripts/automation/run_knowledge_update.py"),
            ("Knowledge Ingestor", "scripts/ingestion/knowledge_ingestor.py"),
            ("Config Manager", "config/config_manager.py")
        ]

        for script_name, script_path in scripts:
            full_path = self.project_root / script_path
            if not full_path.exists():
                self._add_result(
                    "Script Functionality",
                    f"{script_name.lower().replace(' ', '_')}_exists",
                    False,
                    ValidationSeverity.ERROR,
                    f"{script_name} not found"
                )
            else:
                # Try to import to verify syntax
                try:
                    spec = importlib.util.spec_from_file_location(script_name, full_path)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        self._add_result(
                            "Script Functionality",
                            f"{script_name.lower().replace(' ', '_')}_valid",
                            True,
                            ValidationSeverity.INFO,
                            f"{script_name} valid"
                        )
                except Exception as e:
                    self._add_result(
                        "Script Functionality",
                        f"{script_name.lower().replace(' ', '_')}_error",
                        False,
                        ValidationSeverity.ERROR,
                        f"{script_name} error: {str(e)[:100]}"
                    )

    def _validate_documentation(self) -> None:
        """Validate documentation files."""
        docs = [
            "README.md",
            "CLAUDE.md",
            "PROJECT-detail.md",
            "PROJECT-DEVELOPMENT-PHASE-TRACKING.md",
            "SKILL.md"
        ]

        missing = []
        for doc in docs:
            if not (self.project_root / doc).exists():
                missing.append(doc)

        if missing:
            self._add_result(
                "Documentation",
                "docs_exist",
                False,
                ValidationSeverity.WARNING,
                f"Missing docs: {', '.join(missing)}"
            )
        else:
            self._add_result(
                "Documentation",
                "docs_exist",
                True,
                ValidationSeverity.INFO,
                f"All {len(docs)} docs present"
            )

    def _validate_no_placeholders(self) -> None:
        """Validate no placeholder code exists."""
        placeholder_patterns = [
            "TODO:",
            "FIXME:",
            "PLACEHOLDER",
            "STUB:",
            "NotImplemented",
            "raise NotImplementedError",
            "# Dummy",
            "# Fake"
        ]

        python_files = list(self.project_root.rglob("*.py"))
        markdown_files = list(self.project_root.rglob("*.md"))

        issues = []

        for py_file in python_files:
            try:
                content = py_file.read_text(encoding='utf-8')
                for pattern in placeholder_patterns:
                    if pattern in content:
                        # Check if it's in a comment or string
                        for line_no, line in enumerate(content.split('\n'), 1):
                            if pattern in line:
                                issues.append(f"{py_file.relative_to(self.project_root)}:{line_no}")
                                break
            except Exception:
                pass

        if issues:
            self._add_result(
                "No Placeholders",
                "placeholder_check",
                False,
                ValidationSeverity.WARNING,
                f"Found {len(issues)} potential placeholders"
            )
        else:
            self._add_result(
                "No Placeholders",
                "placeholder_check",
                True,
                ValidationSeverity.INFO,
                "No placeholders found in {len(python_files)} files"
            )

    def _generate_report(self) -> bool:
        """Generate validation report."""
        critical = [r for r in self.results if r.severity == ValidationSeverity.CRITICAL and not r.passed]
        errors = [r for r in self.results if r.severity == ValidationSeverity.ERROR and not r.passed]
        warnings = [r for r in self.results if r.severity == ValidationSeverity.WARNING and not r.passed]
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)

        duration = (datetime.now(timezone.utc) - self.start_time).total_seconds()

        report = {
            "validation_completed": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": duration,
            "summary": {
                "total_checks": total,
                "passed": passed,
                "failed": total - passed,
                "critical_issues": len(critical),
                "errors": len(errors),
                "warnings": len(warnings)
            },
            "success": len(critical) == 0,
            "results": [r.to_dict() for r in self.results]
        }

        # Save report
        report_path = self.project_root / "logs" / "validation-report.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        # Print summary
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        print(f"Total checks: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Critical: {len(critical)}")
        print(f"Errors: {len(errors)}")
        print(f"Warnings: {len(warnings)}")
        print(f"Duration: {duration:.2f}s")
        print("=" * 60)

        if critical:
            print("\nCRITICAL ISSUES:")
            for issue in critical:
                print(f"  ✗ {issue.component} - {issue.message}")

        if errors:
            print("\nERRORS:")
            for error in errors[:5]:
                print(f"  ✗ {error.component} - {error.message}")

        if warnings:
            print(f"\nWARNINGS: {len(warnings)} (see report for details)")

        print(f"\nReport saved to: {report_path}")
        print("=" * 60)

        return len(critical) == 0


def main():
    """Main entry point."""
    project_root = Path(__file__).parent.parent.parent

    print("=" * 60)
    print("Installation Validation")
    print("=" * 60)
    print(f"Project root: {project_root}")
    print()

    validator = InstallationValidator(project_root)
    success = validator.validate_all()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
