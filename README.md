# NYC 311 Workflow Automation System

A Computer Science senior capstone exploring rule-based infrastructure complaint prioritization and geographic monitoring. Manhattan is the interactive dashboard prototype; the separate Python grid utility supports borough bounding boxes.

## Features

- Leaflet map, grid-based complaint visualization, search, priority queue and synthetic demo data.
- Browser complaint persistence and explicit save/load of dashboard snapshots to SQLite.
- Python event scoring, SQLite event storage and legacy high-priority complaint escalation.
- Flask API with validated grid and snapshot requests.

## Run locally

Requires Python 3.10+ and internet access for Leaflet and OpenStreetMap tiles.

```sh
python -m venv .venv
# Activate the environment (Windows: .venv\Scripts\activate; macOS/Linux: source .venv/bin/activate)
python -m pip install -r requirements.txt
python workflow_engine/main.py --demo
python workflow_engine/map_api.py
```

Open http://127.0.0.1:5000. Enable demo controls using any non-empty demo value, select a cell and add a complaint or generate synthetic data. Use the snapshot buttons to explicitly save or load the dashboard. Loading replaces browser complaints after confirmation; saving replaces the single server snapshot. Use synthetic data only.

## Architecture

Browser (HTML/CSS/JavaScript + Leaflet) → same-origin Flask API → SQLite dashboard snapshot. The separate Python workflow engine persists scored events and legacy escalation logs in the same configurable database file. Set WORKFLOW_DB to an alternate file path before launching either process.

The dashboard uses sequential Cell-N identifiers and its original JavaScript category and location weights. The Python grid utility uses a 20×20 bounding-box grid (A1–T20); its scoring is severity × (size + quantity) × borough weight × grid weight. These models are distinct; dashboard snapshots do not automatically create Python events or escalation logs.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests use temporary SQLite files and Flask's test client. Browser interaction and external map resources require separate manual testing.

## Limitations and security

Local single-user demonstration, not a production municipal service. Demo controls are not authentication. Do not expose the server publicly or enter sensitive information. No automatic NYC 311 ingestion, scheduled processing, SLA enforcement or live municipal integration is claimed. The snapshot API is explicit, not continuous synchronization. See SECURITY-NOTES.md. Historical credentials remain in Git history.

## Author

Anthony Schoonmaker — SUNY New Paltz Computer Science capstone, Spring 2026.

## Screenshots and validation

Actual Edge browser captures using synthetic complaints:

![Priority dashboard](docs/screenshots/dashboard.png)

![Complaint search and snapshot restoration](docs/screenshots/complaint-search.png)

Validated December 2, 2026 on Windows with Python 3.14.4 and Flask 3.1.3: seven unit tests passed, CLI event persistence and HTTP snapshot restart checks passed, and browser checks covered 392 grid cells, map tiles, complaint submission, search, clearing, snapshot restoration, demo generation and repeated switching among all three visualization modes. Grid selection in the automated complaint test used the application selection function. The Python requirements audit reported no known vulnerabilities after the Flask upgrade; this is not a full security certification. Browser tests used synthetic data only.
