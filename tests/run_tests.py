"""
Test runner script for all test suites.
Supports environment selection and test type filtering.
"""
import sys
import os
from pathlib import Path
import subprocess


def run_tests(test_type="all", environment="dev", verbose=False):
    """
    Run tests with specified configuration.
    
    Args:
        test_type: "unit", "integration", "e2e", or "all"
        environment: "dev", "qa", "staging", "prod", "docker"
        verbose: Enable verbose output
    """
    # Set environment
    os.environ["TEST_ENV"] = environment
    
    print("="*70)
    print(f"🧪 Running {test_type.upper()} Tests")
    print(f"🌍 Environment: {environment}")
    print("="*70)
    
    # Determine test path
    test_dir = Path(__file__).parent
    
    if test_type == "unit":
        test_path = test_dir / "unit"
    elif test_type == "integration":
        test_path = test_dir / "integration"
    elif test_type == "e2e":
        test_path = test_dir / "e2e"
    else:
        test_path = test_dir
    
    # Build pytest command
    cmd = [
        sys.executable,
        "-m", "pytest",
        str(test_path),
        "-v" if verbose else "",
        "--tb=short",
        f"--rootdir={test_dir}"
    ]
    
    # Filter empty strings
    cmd = [c for c in cmd if c]
    
    print(f"\n📋 Command: {' '.join(cmd)}\n")
    
    # Run tests
    result = subprocess.run(cmd)
    
    return result.returncode


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run Event Enrollment System tests")
    parser.add_argument(
        "--type", "-t",
        choices=["unit", "integration", "e2e", "all"],
        default="all",
        help="Type of tests to run"
    )
    parser.add_argument(
        "--env", "-e",
        choices=["dev", "qa", "staging", "prod", "docker"],
        default="dev",
        help="Environment configuration to use"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Run tests
    exit_code = run_tests(
        test_type=args.type,
        environment=args.env,
        verbose=args.verbose
    )
    
    # Print summary
    print("\n" + "="*70)
    if exit_code == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed")
    print("="*70)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
