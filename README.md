# Smart Expense Tracker API

A REST API for managing personal expenses built with Python and FastAPI. Supports adding, viewing, filtering, searching, totaling, and deleting expenses with in-memory storage.

## Features

- Add an expense (title, amount, category, date)
- View all expenses
- Filter expenses by category
- Search expenses by title or category
- Calculate total expenses (overall and by category)
- Delete an expense
- Monthly summary endpoint

## Setup

```bash
python -m venv .venv
```

Then activate the virtual environment:

- **Windows**:
  ```bash
  .venv\Scripts\activate
  ```
- **macOS/Linux**:
  ```bash
  source .venv/bin/activate
  ```

## Installation

```bash
pip install -r requirements.txt
```

## Running the Server

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

The API docs will be available at `http://localhost:8000/docs`.

## Running Tests

```bash
pytest tests/ -v
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /expenses | Add a new expense |
| GET | /expenses | List all expenses (optional: `?category=`, `?search=`) |
| GET | /expenses/{id} | Get a specific expense |
| PUT | /expenses/{id} | Update an expense |
| DELETE | /expenses/{id} | Delete an expense |
| GET | /expenses/total | Get total of all expenses |
| GET | /expenses/total/by-category | Get totals grouped by category |
| GET | /expenses/summary/monthly | Get monthly summary (query params: `year`, `month`) |
