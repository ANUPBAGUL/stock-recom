# Virtual Environment Setup

## Windows Command Prompt

```cmd
setup_venv.bat
```

This will:
1. Create virtual environment in `venv/` folder
2. Activate it
3. Install all dependencies from `requirements.txt`

## Windows PowerShell

```powershell
.\setup_venv.ps1
```

Same as above but for PowerShell.

## Manual Setup (if scripts don't work)

### 1. Create Virtual Environment
```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Verify Installation

```bash
python -m pytest test_common.py test_api.py -v
```

## Run API Server

```bash
python -m uvicorn main:app --reload --port 8000
```

## Deactivate Virtual Environment

```bash
deactivate
```

## Troubleshooting

### PowerShell execution policy error
If you get an execution policy error in PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Virtual environment not activating
Make sure you're in the project directory and run the activation command again.

### Pip install fails
Try upgrading pip first:
```bash
python -m pip install --upgrade pip
```

Then install requirements:
```bash
pip install -r requirements.txt
```
