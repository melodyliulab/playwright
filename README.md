# Playwright Practice

This repository contains examples and experiments for learning how Playwright works.

## Prerequisites

- Python
- `pip`
- A virtual environment

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

For Command Prompt, activate the environment with:

```bat
.venv\Scripts\activate.bat
```

Install the test dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Install the Chromium browser used by the tests:

```powershell
python -m playwright install chromium
```

Run the tests:

```powershell
python -m pytest demo2.py
```

Screenshots and Playwright traces for failed tests are saved in `test-results/`.
Open a trace with `python -m playwright show-trace test-results/<test-name>.zip`.

GitHub Actions runs the same test suite on pushes and pull requests.