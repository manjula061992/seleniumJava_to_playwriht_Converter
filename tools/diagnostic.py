#!/usr/bin/env python3
import os
import sys
import subprocess
from pathlib import Path

print("=" * 60)
print("Selenium-to-Playwright Converter - Diagnostic Check")
print("=" * 60)

checks = []

# 1. Check Node
try:
    result = subprocess.run(['node', '-v'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        checks.append(('✓ Node.js', result.stdout.strip(), True))
    else:
        checks.append(('✗ Node.js', 'Found but error: ' + result.stderr, False))
except FileNotFoundError:
    checks.append(('✗ Node.js', 'Not found in PATH', False))
except Exception as e:
    checks.append(('✗ Node.js', str(e), False))

# 2. Check npm
try:
    result = subprocess.run(['npm', '-v'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        checks.append(('✓ npm', result.stdout.strip(), True))
    else:
        checks.append(('✗ npm', 'Found but error: ' + result.stderr, False))
except FileNotFoundError:
    checks.append(('✗ npm', 'Not found in PATH', False))
except Exception as e:
    checks.append(('✗ npm', str(e), False))

# 3. Check Python
try:
    result = subprocess.run(['python', '--version'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        checks.append(('✓ Python', result.stdout.strip(), True))
    else:
        checks.append(('✗ Python', 'Found but error: ' + result.stderr, False))
except FileNotFoundError:
    checks.append(('✗ Python', 'Not found in PATH (try python3)', False))
except Exception as e:
    checks.append(('✗ Python', str(e), False))

# 4. Check javalang
try:
    import javalang
    checks.append(('✓ javalang', 'Installed', True))
except ImportError:
    checks.append(('✗ javalang', 'Not installed. Run: pip install javalang', False))
except Exception as e:
    checks.append(('✗ javalang', str(e), False))

# 5. Check package.json exists
pkg_path = Path(__file__).parent.parent / 'package.json'
if pkg_path.exists():
    checks.append(('✓ package.json', str(pkg_path), True))
else:
    checks.append(('✗ package.json', 'Not found at project root', False))

# 6. Check node_modules
nm_path = Path(__file__).parent.parent / 'node_modules'
if nm_path.exists():
    checks.append(('✓ node_modules', 'Dependencies installed', True))
else:
    checks.append(('✗ node_modules', 'Not found. Run: npm install', False))

# 7. Check server.js
srv_path = Path(__file__).parent.parent / 'server.js'
if srv_path.exists():
    checks.append(('✓ server.js', str(srv_path), True))
else:
    checks.append(('✗ server.js', 'Not found at project root', False))

# 8. Check public/index.html
html_path = Path(__file__).parent.parent / 'public' / 'index.html'
if html_path.exists():
    checks.append(('✓ public/index.html', str(html_path), True))
else:
    checks.append(('✗ public/index.html', 'Not found', False))

# 9. Check tools/convert.py
conv_path = Path(__file__).parent / 'convert.py'
if conv_path.exists():
    checks.append(('✓ tools/convert.py', str(conv_path), True))
else:
    checks.append(('✗ tools/convert.py', 'Not found', False))

# Print results
print("\nDiagnostic Results:\n")
for check_name, details, passed in checks:
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {check_name}: {details}")

# Summary
failed = [c for c in checks if not c[2]]
print("\n" + "=" * 60)
if not failed:
    print("✓ All checks passed! Try running: npm run start")
else:
    print(f"✗ {len(failed)} check(s) failed:")
    for check_name, details, _ in failed:
        print(f"  - {check_name}: {details}")
    print("\nFix the above issues and re-run this diagnostic.")
print("=" * 60)
