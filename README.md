# Buguard_AI

Track B: AI Applications for BugGuard Asset Management

## Overview

This project provides a small FastAPI app that imports asset data into SQLite and exposes a local asset analysis layer for simple queries and reports.

## Setup

1. Install Python 3.11+ and Docker.
2. Copy `.env.example` to `.env`.
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
5. Open API docs at `http://localhost:8000/docs`.

## Features

- Bulk asset import with deduplication and lifecycle handling.
- Asset query list with filtering, pagination, and full-text search.
- Local asset analysis endpoint for simple query matching and report generation.
- SQLite persistence and SQLAlchemy schema.

## API

- `POST /assets/import`
- `GET /assets`
- `GET /assets/{asset_id}`
- `POST /analysis/query`
- `POST /analysis/report`

## Testing

Run:
```bash
pytest
```
