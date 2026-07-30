"""
Automation script for running knowledge update with full logging.
Executes the knowledge updater with proper error handling and reporting.
"""

import json
import logging
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("knowledge_update")


class KnowledgeUpdateRunner:
    """Manages knowledge update execution."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.updater_path = project_root / "tools" / "knowledge_updater.py"
        self.log_dir = project_root / "logs" / "knowledge"

    def run(
        self,
        dry_run: bool = False,
        news_only: bool = False,
        keywords: list = None
    ) -> Dict[str, Any]:
        """Execute knowledge update with reporting."""
        self.log_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        log_file = self.log_dir / f"update_{timestamp}.log"

        logger.info(f"Starting knowledge update (log: {log_file})")

        # Build command
        cmd = [sys.executable, str(self.updater_path)]
        if dry_run:
            cmd.append("--dry-run")
        if news_only:
            cmd.append("--news-only")
        if keywords:
            cmd.extend(["--keywords"] + keywords)

        # Execute with output capture
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,  # 10 minutes
                cwd=str(self.project_root)
            )

            # Save output to log file
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(f"Knowledge Update Run - {datetime.now(timezone.utc).isoformat()}\n")
                f.write(f"Command: {' '.join(cmd)}\n")
                f.write(f"\n=== STDOUT ===\n{result.stdout}\n")
                if result.stderr:
                    f.write(f"\n=== STDERR ===\n{result.stderr}\n")
                f.write(f"\n=== EXIT CODE ===\n{result.returncode}\n")

            # Parse results
            output = result.stdout
            appended_count = 0
            candidate_count = 0

            for line in output.split('\n'):
                if "[INFO] appended" in line:
                    try:
                        appended_count = int(line.split()[-1])
                    except ValueError:
                        pass
                if "[INFO] candidates:" in line:
                    try:
                        candidate_count = int(line.split()[-1])
                    except ValueError:
                        pass

            return {
                "success": result.returncode == 0,
                "appended_count": appended_count,
                "candidate_count": candidate_count,
                "log_file": str(log_file),
                "exit_code": result.returncode,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

        except subprocess.TimeoutExpired:
            logger.error("Knowledge update timed out")
            return {
                "success": False,
                "error": "timeout",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Knowledge update failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Run knowledge update")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--news-only", action="store_true")
    parser.add_argument("--keywords", nargs="+", default=[])

    args = parser.parse_args()

    project_root = Path(__file__).parent.parent.parent
    runner = KnowledgeUpdateRunner(project_root)

    result = runner.run(
        dry_run=args.dry_run,
        news_only=args.news_only,
        keywords=args.keywords
    )

    print(json.dumps(result, indent=2))
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
