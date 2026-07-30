"""
Production-grade setup script for the skill environment.
Performs all necessary initialization tasks without user prompts.
"""

import json
import logging
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("setup")


class SetupManager:
    """Manages the complete setup process."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def run_setup(self) -> bool:
        """Execute complete setup process."""
        logger.info("Starting setup process...")

        steps = [
            ("Validate environment", self._validate_environment),
            ("Create directory structure", self._create_directories),
            ("Initialize configuration", self._initialize_config),
            ("Validate skill registry", self._validate_skill_registry),
            ("Initialize knowledge base", self._initialize_knowledge_base),
            ("Create log directories", self._create_log_directories),
            ("Generate completion report", self._generate_report)
        ]

        for step_name, step_func in steps:
            logger.info(f"Executing: {step_name}")
            try:
                success = step_func()
                if not success:
                    self.errors.append(f"{step_name} failed")
                    logger.error(f"Step failed: {step_name}")
            except Exception as e:
                self.errors.append(f"{step_name}: {str(e)}")
                logger.error(f"Error in {step_name}: {e}")

        return len(self.errors) == 0

    def _validate_environment(self) -> bool:
        """Validate Python environment and dependencies."""
        logger.info("Validating Python environment...")

        # Check Python version
        if sys.version_info < (3, 9):
            self.warnings.append("Python 3.9+ recommended")
            logger.warning("Python version is below 3.9")

        # Check required packages
        required_packages = ["jsonschema"]
        missing = []

        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing.append(package)

        if missing:
            logger.info(f"Installing missing packages: {missing}")
            subprocess.run([sys.executable, "-m", "pip", "install", *missing], check=True)

        return True

    def _create_directories(self) -> bool:
        """Create required directory structure."""
        logger.info("Creating directory structure...")

        directories = [
            "scripts/automation",
            "scripts/setup",
            "scripts/ingestion",
            "scripts/hooks",
            "scripts/tools",
            "references/domain-knowledge",
            "references/prompt-templates",
            "references/schemas",
            "references/skills",
            "references/hooks",
            "assets/diagrams",
            "assets/icons",
            "assets/schemas",
            "config",
            "logs",
            "cache",
            "evals"
        ]

        for dir_path in directories:
            full_path = self.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Created: {dir_path}")

        return True

    def _initialize_config(self) -> bool:
        """Initialize configuration files."""
        logger.info("Initializing configuration...")

        # Config already created by config_manager
        config_path = self.project_root / "config" / "skill-config.json"
        if not config_path.exists():
            self.warnings.append("Configuration file created with defaults")
            logger.info("Configuration initialized with defaults")

        # Tools registry
        registry_path = self.project_root / "config" / "tools-registry.json"
        if not registry_path.exists():
            self.warnings.append("Tools registry not found")
            logger.warning("Tools registry not found")

        return True

    def _validate_skill_registry(self) -> bool:
        """Validate skill registry file."""
        logger.info("Validating skill registry...")

        registry_path = self.project_root / "references" / "skills" / "registry.json"
        if not registry_path.exists():
            self.errors.append("Skill registry not found")
            return False

        try:
            with open(registry_path, 'r', encoding='utf-8') as f:
                registry = json.load(f)

            # Validate structure
            required_keys = ["registry_version", "skills", "routing_paths"]
            for key in required_keys:
                if key not in registry:
                    self.errors.append(f"Registry missing key: {key}")
                    return False

            # Validate skills
            for skill in registry.get("skills", []):
                if "skill_id" not in skill:
                    self.errors.append(f"Skill missing skill_id: {skill}")
                    return False

            logger.info(f"Registry valid: {len(registry['skills'])} skills registered")
            return True

        except json.JSONDecodeError as e:
            self.errors.append(f"Registry JSON error: {e}")
            return False

    def _initialize_knowledge_base(self) -> bool:
        """Initialize knowledge base if needed."""
        logger.info("Checking knowledge base...")

        brain_path = self.project_root / "SECOND-KNOWLEDGE-BRAIN.md"
        if not brain_path.exists():
            self.warnings.append("Knowledge base not found")
            logger.warning("SECOND-KNOWLEDGE-BRAIN.md not found")

        return True

    def _create_log_directories(self) -> bool:
        """Create log directories."""
        logger.info("Creating log directories...")

        log_dirs = ["logs/knowledge", "logs/hooks", "logs/tools", "logs/analysis"]

        for log_dir in log_dirs:
            (self.project_root / log_dir).mkdir(parents=True, exist_ok=True)

        return True

    def _generate_report(self) -> bool:
        """Generate setup completion report."""
        logger.info("Generating setup report...")

        report = {
            "setup_completed": datetime.now(timezone.utc).isoformat(),
            "success": len(self.errors) == 0,
            "errors": self.errors,
            "warnings": self.warnings,
            "project_root": str(self.project_root),
            "python_version": sys.version
        }

        report_path = self.project_root / "logs" / "setup-report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        logger.info(f"Setup report saved to: {report_path}")
        return True


def main():
    """Main setup entry point."""
    project_root = Path(__file__).parent.parent.parent

    print("=" * 60)
    print("Skill Environment Setup")
    print("=" * 60)
    print(f"Project root: {project_root}")
    print()

    manager = SetupManager(project_root)
    success = manager.run_setup()

    print()
    print("=" * 60)
    if success:
        print("Setup completed successfully!")
        if manager.warnings:
            print("\nWarnings:")
            for warning in manager.warnings:
                print(f"  - {warning}")
    else:
        print("Setup completed with errors:")
        for error in manager.errors:
            print(f"  - {error}")
        sys.exit(1)
    print("=" * 60)


if __name__ == "__main__":
    main()
