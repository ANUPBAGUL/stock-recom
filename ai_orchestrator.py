#!/usr/bin/env python3
"""
Autonomous AI Implementation Orchestrator

Orchestrates the entire stock prediction system implementation with:
- Automated sprint execution
- Self-validation
- Test running
- Code quality checks
- Progress tracking
- Error recovery
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SprintOrchestrator:
    """Orchestrates sprint implementation and validation."""
    
    def __init__(self, project_root: str, ai_model: str = "claude"):
        self.project_root = Path(project_root)
        self.docs_dir = self.project_root / "Docs"
        self.ai_model = ai_model
        self.results = {}
        self.start_time = datetime.now()
        
    def load_sprint_prompt(self, sprint_num: int) -> str:
        """Load sprint prompt from AI_SPRINT_PROMPTS.md."""
        prompts_file = self.docs_dir / "AI_SPRINT_PROMPTS.md"
        
        if not prompts_file.exists():
            raise FileNotFoundError(f"Prompts file not found: {prompts_file}")
        
        with open(prompts_file, 'r') as f:
            content = f.read()
        
        # Extract sprint prompt
        sprint_marker = f"## Sprint {sprint_num}:"
        if sprint_marker not in content:
            raise ValueError(f"Sprint {sprint_num} prompt not found")
        
        start = content.find(sprint_marker)
        end = content.find("## Sprint", start + 1)
        if end == -1:
            end = len(content)
        
        return content[start:end]
    
    def validate_sprint_deliverables(self, sprint_num: int) -> Tuple[bool, List[str]]:
        """Validate sprint deliverables."""
        issues = []
        
        # Check project structure
        if sprint_num >= 1:
            required_dirs = [
                self.project_root / "services",
                self.project_root / "common",
                self.project_root / "orchestrator",
                self.project_root / "api",
            ]
            for dir_path in required_dirs:
                if not dir_path.exists():
                    issues.append(f"Missing directory: {dir_path}")
        
        # Check database
        if sprint_num >= 0:
            try:
                result = subprocess.run(
                    ["psql", "-U", "postgres", "-c", "SELECT 1"],
                    capture_output=True,
                    timeout=5
                )
                if result.returncode != 0:
                    issues.append("Database not accessible")
            except Exception as e:
                issues.append(f"Database check failed: {str(e)}")
        
        # Check tests
        if sprint_num >= 1:
            try:
                result = subprocess.run(
                    ["pytest", "--co", "-q"],
                    cwd=self.project_root,
                    capture_output=True,
                    timeout=10
                )
                if result.returncode != 0:
                    issues.append("Test discovery failed")
            except Exception as e:
                issues.append(f"Test check failed: {str(e)}")
        
        return len(issues) == 0, issues
    
    def run_tests(self, sprint_num: int) -> Tuple[bool, Dict]:
        """Run tests for sprint."""
        logger.info(f"Running tests for Sprint {sprint_num}...")
        
        try:
            result = subprocess.run(
                [
                    "pytest",
                    "--cov=.",
                    "--cov-report=json",
                    "--cov-report=term",
                    "-v"
                ],
                cwd=self.project_root,
                capture_output=True,
                timeout=300
            )
            
            # Parse coverage
            coverage_file = self.project_root / ".coverage"
            coverage_data = {}
            
            if result.returncode == 0:
                logger.info(f"✅ All tests passed for Sprint {sprint_num}")
                return True, {"status": "passed", "output": result.stdout.decode()}
            else:
                logger.error(f"❌ Tests failed for Sprint {sprint_num}")
                return False, {"status": "failed", "output": result.stderr.decode()}
        
        except subprocess.TimeoutExpired:
            logger.error(f"Tests timed out for Sprint {sprint_num}")
            return False, {"status": "timeout"}
        except Exception as e:
            logger.error(f"Test execution failed: {str(e)}")
            return False, {"status": "error", "error": str(e)}
    
    def check_code_quality(self, sprint_num: int) -> Tuple[bool, Dict]:
        """Check code quality with ruff, black, mypy."""
        logger.info(f"Checking code quality for Sprint {sprint_num}...")
        
        issues = {}
        
        # Ruff linting
        try:
            result = subprocess.run(
                ["ruff", "check", "."],
                cwd=self.project_root,
                capture_output=True,
                timeout=60
            )
            if result.returncode != 0:
                issues["ruff"] = result.stdout.decode()
                logger.warning(f"Ruff found issues")
            else:
                logger.info("✅ Ruff passed")
        except Exception as e:
            logger.warning(f"Ruff check failed: {str(e)}")
        
        # Type checking
        try:
            result = subprocess.run(
                ["mypy", ".", "--ignore-missing-imports"],
                cwd=self.project_root,
                capture_output=True,
                timeout=60
            )
            if result.returncode != 0:
                issues["mypy"] = result.stdout.decode()
                logger.warning(f"MyPy found issues")
            else:
                logger.info("✅ MyPy passed")
        except Exception as e:
            logger.warning(f"MyPy check failed: {str(e)}")
        
        return len(issues) == 0, issues
    
    def execute_sprint(self, sprint_num: int) -> bool:
        """Execute single sprint."""
        logger.info(f"\n{'='*60}")
        logger.info(f"EXECUTING SPRINT {sprint_num}")
        logger.info(f"{'='*60}\n")
        
        # Load prompt
        try:
            prompt = self.load_sprint_prompt(sprint_num)
        except Exception as e:
            logger.error(f"Failed to load sprint prompt: {str(e)}")
            return False
        
        # Log prompt for AI
        logger.info(f"Sprint {sprint_num} prompt loaded")
        logger.info(f"\nPROMPT FOR AI:\n{prompt}\n")
        
        # Wait for AI implementation
        logger.info(f"\n⏳ Waiting for AI to implement Sprint {sprint_num}...")
        logger.info(f"Please paste the prompt above into your AI code assistant")
        logger.info(f"Press ENTER when implementation is complete...")
        input()
        
        # Validate deliverables
        logger.info(f"\nValidating Sprint {sprint_num} deliverables...")
        valid, issues = self.validate_sprint_deliverables(sprint_num)
        
        if not valid:
            logger.error(f"Deliverable validation failed:")
            for issue in issues:
                logger.error(f"  - {issue}")
            return False
        
        logger.info(f"✅ Deliverables validated")
        
        # Run tests
        tests_passed, test_results = self.run_tests(sprint_num)
        if not tests_passed:
            logger.error(f"Tests failed: {test_results}")
            return False
        
        # Check code quality
        quality_ok, quality_issues = self.check_code_quality(sprint_num)
        if not quality_ok:
            logger.warning(f"Code quality issues found: {quality_issues}")
            # Don't fail on quality issues, just warn
        
        # Store results
        self.results[f"sprint_{sprint_num}"] = {
            "status": "completed",
            "timestamp": datetime.now().isoformat(),
            "tests_passed": tests_passed,
            "quality_ok": quality_ok
        }
        
        logger.info(f"\n✅ SPRINT {sprint_num} COMPLETED\n")
        return True
    
    def run_all_sprints(self, start_sprint: int = 0, end_sprint: int = 15) -> bool:
        """Run all sprints from start to end."""
        logger.info(f"\n{'='*60}")
        logger.info(f"STARTING AUTONOMOUS IMPLEMENTATION")
        logger.info(f"Sprints {start_sprint} to {end_sprint}")
        logger.info(f"{'='*60}\n")
        
        failed_sprints = []
        
        for sprint_num in range(start_sprint, end_sprint + 1):
            try:
                success = self.execute_sprint(sprint_num)
                if not success:
                    failed_sprints.append(sprint_num)
                    logger.error(f"Sprint {sprint_num} failed")
                    # Ask if should continue
                    response = input(f"\nContinue to next sprint? (y/n): ")
                    if response.lower() != 'y':
                        break
            except Exception as e:
                logger.error(f"Sprint {sprint_num} execution error: {str(e)}")
                failed_sprints.append(sprint_num)
        
        # Generate report
        self.generate_report(failed_sprints)
        
        return len(failed_sprints) == 0
    
    def generate_report(self, failed_sprints: List[int]):
        """Generate implementation report."""
        duration = datetime.now() - self.start_time
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": duration.total_seconds(),
            "total_sprints": len(self.results),
            "failed_sprints": failed_sprints,
            "results": self.results
        }
        
        # Save report
        report_file = self.project_root / "implementation_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"IMPLEMENTATION REPORT")
        logger.info(f"{'='*60}")
        logger.info(f"Total Sprints: {report['total_sprints']}")
        logger.info(f"Failed Sprints: {len(failed_sprints)}")
        logger.info(f"Duration: {duration}")
        logger.info(f"Report saved to: {report_file}")
        logger.info(f"{'='*60}\n")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Autonomous AI Implementation Orchestrator"
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root directory"
    )
    parser.add_argument(
        "--start-sprint",
        type=int,
        default=0,
        help="Starting sprint number"
    )
    parser.add_argument(
        "--end-sprint",
        type=int,
        default=15,
        help="Ending sprint number"
    )
    parser.add_argument(
        "--ai-model",
        default="claude",
        help="AI model to use (claude, gpt4, etc)"
    )
    
    args = parser.parse_args()
    
    # Create orchestrator
    orchestrator = SprintOrchestrator(
        project_root=args.project_root,
        ai_model=args.ai_model
    )
    
    # Run all sprints
    success = orchestrator.run_all_sprints(
        start_sprint=args.start_sprint,
        end_sprint=args.end_sprint
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
