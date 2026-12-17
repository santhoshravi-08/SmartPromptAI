# SMART PROMPT AI

A tool that helps people write better prompts for AI systems. It detects
what a prompt is about, improves it, scores its quality and suggests
ready-made prompt templates.

## What it does

- **Recommends** prompt templates for the detected category.
- **Optimizes** a prompt by adding a missing role and output format.
  The user's own words are never changed.
- **Evaluates** prompt quality from 0 to 100 using transparent rules,
  before and after optimization.
- **Remembers** your history, lets you rate results and save favorites.

The score measures the quality of the prompt, not the quality of an AI
model's answer.

## Setup (Windows, PowerShell)

```powershell
cd SmartPromptAI
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Live demo

https://smartpromptai-2yftjdhwapp9bnfybrg5f9.streamlit.app/

History on the demo is temporary and resets when the app restarts.

## Run the app

```powershell
python -m streamlit run app\streamlit_app.py
```

Saved history is stored locally in `data\processed\smart_prompt.db`
(not committed to Git).

## Run the tests

```powershell
python -m unittest discover -s tests
```

## Project structure

```text
SmartPromptAI/
├── app/                  Streamlit user interface
├── src/
│   ├── preprocessing/    validation, cleaning, prompt analysis
│   ├── recommendation/   categories, classifier, templates, recommender
│   ├── optimization/     missing parts, suggestions, optimizer, improver
│   ├── evaluation/       prompt quality scoring
│   └── database/         SQLite history, feedback, saved prompts
├── tests/                automated unit tests
├── docs/                 documentation
└── data/                 local data (ignored by Git)
```

`src/optimization/improver.py` (`improve_prompt`) is the single entry
point that combines all modules.

## Technology

Python, Streamlit and SQLite (standard library). Everything is free and
open source, with no paid API dependencies.

## Status

Working MVP. See `docs/architecture.md` for the design and known
limitations.