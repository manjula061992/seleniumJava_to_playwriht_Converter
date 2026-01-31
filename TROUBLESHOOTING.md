# Troubleshooting Guide

## Step 1: Run Diagnostic

```powershell
cd "C:\Users\Manjula\Documents\AI Class Task\Project2-Selenium2PlaywrightConverter"
python tools\diagnostic.py
```

This will check:
- Node.js and npm are installed
- Python is installed and in PATH
- javalang module is available
- Project files exist
- node_modules are installed

## Step 2: Fix Issues Based on Diagnostic Output

### Issue: Node.js not found
**Fix:**
```powershell
# Run setup script as Administrator
Set-ExecutionPolicy Bypass -Scope Process -Force
.\tools\setup_env.ps1
# Wait for it to complete (may take several minutes)
```

### Issue: npm or Python path issues
**Fix (Windows):**
1. Open System Properties (Win+X → System)
2. Click "Advanced system settings"
3. Click "Environment Variables" button
4. Under "User variables", click "New"
5. Add paths to Node and Python installation folders
6. Restart PowerShell

### Issue: javalang not installed
**Fix:**
```powershell
python -m pip install javalang
# Or if using Python 3
python3 -m pip install javalang
```

### Issue: node_modules not installed
**Fix:**
```powershell
cd "C:\Users\Manjula\Documents\AI Class Task\Project2-Selenium2PlaywrightConverter"
npm install
```

## Step 3: Start the UI

```powershell
npm run start
```

You should see:
```
Converter UI listening on http://localhost:3000
```

Open http://localhost:3000 in your browser.

## Step 4: Test Conversion

Paste a Java/TestNG file in the textarea and click Convert. If it still fails, check the browser console (F12) and PowerShell terminal for error messages.

## Common Issues

| Error | Solution |
|-------|----------|
| `Cannot find module 'express'` | Run `npm install` |
| `python: command not found` | Install Node, add Python to PATH, or use `python3` |
| `ModuleNotFoundError: No module named 'javalang'` | Run `pip install javalang` |
| `Port 3000 already in use` | Kill process on port 3000 or use different port (edit PORT in server.js) |
| `EACCES permission denied` | Run PowerShell as Administrator |

