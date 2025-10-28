# Project Samarth — Build for Bharat Fellowship 2026

Short project README for the workspace. This repository contains a small Streamlit app and a QA utility that work with the included datasets.

## Contents

- `streamlit_app.py` — Streamlit frontend to explore the project (main app).
- `qa_system.py` — Question-answering utility (CLI / module) used by the application logic.
- `requirements.txt` — Python dependencies for the project.
- `app/` — Application source files (if present).
- `data/` — CSV datasets used by the app. Current files:
  - `All-India_-Crop-wise-Area,-Production-&-Yield.csv`
  - `Sub_Division_IMD_2017.csv`

## Purpose

This workspace is an analysis/interactive demo focused on agricultural datasets and related QA utilities prepared for the Build for Bharat Fellowship 2026. It provides an interface (Streamlit) for exploration and a lightweight QA system for querying the data.

## Requirements

Python 3.8+ is recommended. All Python dependency pins (if any) are in `requirements.txt`.

## Setup (Windows PowerShell)

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

Note: If PowerShell blocks script execution, run PowerShell as Administrator and temporarily allow the policy with:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Run the Streamlit app

From the project root run:

```powershell
streamlit run streamlit_app.py
```

This will open a browser tab showing the app interface. If Streamlit reports errors on import, ensure you have the packages from `requirements.txt` installed in the active venv.

## Run the QA utility

`qa_system.py` is a standalone script in the project root. Depending on how it's implemented you can run it directly. Typical examples:

```powershell
# basic run (if script accepts CLI args)
python qa_system.py

# or if it exposes functions, run via an interactive session
python -c "import qa_system; print('See qa_system module for usage')"
```

If the script requires specific arguments or configuration, open `qa_system.py` to see the expected inputs (or check the top-level comments/docstring).

## Data

Datasets live in the `data/` folder. They are not modified by the app unless explicitly saved. Keep original CSVs backed up if you plan to run preprocessing.

## Development notes

- Follow standard Python conventions (virtual env, linting).
- To add new dependencies update `requirements.txt` and re-run `pip install -r requirements.txt`.
- If you add heavy models or large data, consider placing them under `data/` and adding instructions here.

## Tests

There aren't automated tests included in the repository currently. A recommended follow-up is to add a small test suite (pytest) covering:

- `qa_system` basic parsing and expected outputs
- Streamlit app functions that can be unit-tested (data loaders, transformers)

## Contributing

If you plan to contribute:

1. Fork the repo/create a branch.
2. Add small, focused commits.
3. Update `requirements.txt` if you add dependencies.

## License & Attribution

No license file is included. If you plan to publish or share, add a `LICENSE` file with your preferred license.

## Contact

For questions about the project structure or usage, inspect the top of `streamlit_app.py` and `qa_system.py` for author comments or reach out to the repository owner.
