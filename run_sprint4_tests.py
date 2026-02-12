#!/usr/bin/env python
"""Quick test runner for Sprint 4 mock tests."""

import subprocess
import sys

result = subprocess.run(
    [sys.executable, '-m', 'pytest', 'test_sprint4_mock.py', '-v', '--tb=no'],
    capture_output=True,
    text=True
)

# Print output
print(result.stdout)
print(result.stderr)

# Extract summary
lines = result.stdout.split('\n')
for line in lines:
    if 'passed' in line or 'failed' in line or 'error' in line:
        if '==' in line:
            print(f"\n✅ {line}")

sys.exit(result.returncode)
