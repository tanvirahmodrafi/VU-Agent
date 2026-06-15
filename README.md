# AI Marketing Automation System

A simple AI Marketing Automation System built with **FastAPI**, **SQLite**, and **APScheduler**. It generates mock marketing text and image URLs from a prompt, stores campaigns, and automatically "sends" SMS messages to the target phone number at the scheduled time (printed to the console).

## Features

- Generate marketing text from a prompt (mock generator).
- Generate a marketing image URL from a prompt (uses `picsum.photos`).
- Create, list, fetch, and delete campaigns stored in SQLite.
- Background scheduler dispatches campaigns at the scheduled time.
- Pending campaigns are rescheduled on app restart.
- Trigger immediate send for testing.
- Logging across all services.
- REST API with auto-generated OpenAPI docs.

## Project structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app + routes
│   ├── database.py              # SQLAlchemy models + SQLite engine
│   ├── models.py                # Pydantic schemas
│   ├── logger.py                # Logging setup
│   └── services/
│       ├── __init__.py
│       ├── text_generator.py    # Mock marketing text generator
│       ├── image_generator.py   # Mock image URL generator
│       ├── sms_sender.py        # Console-based SMS simulator
│       └── scheduler.py         # APScheduler wrapper
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- pip

## Tech stack

FastAPI · SQLAlchemy 2 · Pydantic 2 · APScheduler · SQLite · Uvicorn

## Setup

```bash
# 1. (Recommended) Create a virtual environment
python3 -m venv .venv

# Activate it
# macOS / Linux:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (cmd):
.venv\Scripts\activate.bat

# 2. Install dependencies
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- API root: <http://127.0.0.1:8000/>
- Interactive docs (Swagger UI): <http://127.0.0.1:8000/docs>
- OpenAPI JSON: <http://127.0.0.1:8000/openapi.json>

SQLite database file `campaigns.db` will be created automatically in the working directory.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/` | Service info |
| `POST` | `/generate/text` | Generate marketing text from a prompt |
| `POST` | `/generate/image` | Generate a marketing image URL from a prompt |
| `POST` | `/campaigns` | Create and schedule a new campaign |
| `GET`  | `/campaigns` | List all campaigns |
| `GET`  | `/campaigns/{id}` | Get a single campaign |
| `DELETE` | `/campaigns/{id}` | Cancel and delete a campaign |
| `POST` | `/campaigns/{id}/send-now` | Trigger immediate send (testing) |

## Example: create a campaign

```bash
curl -X POST http://127.0.0.1:8000/campaigns \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_name": "AI Course Launch",
    "prompt": "Promote our new AI course",
    "phone": "01913828774",
    "schedule_time": "2026-06-15T10:00:00"
  }'
```

> `schedule_time` accepts both ISO-8601 (`2026-06-15T10:00:00`) and the
> space-separated form from the spec (`2026-06-15 10:00:00`).

When the scheduled time arrives, the SMS sender prints to the console:

```
Sending marketing message to 01913828774

Campaign: AI Course Launch

Generated Text:
🚀 Promote our new AI course! Don't miss out — limited spots available. Sign up today!

Generated Image:
https://picsum.photos/seed/promote-our-new-ai-course/800/600
```

## Quick test without waiting

Create a campaign with any future time, then trigger an immediate send:

```bash
curl -X POST http://127.0.0.1:8000/campaigns/1/send-now
```

## Notes

- Mock generators are used (no real LLM/SMS calls).
- Campaign state (`pending`, `sent`, `failed`) is persisted in SQLite.
- On restart, pending campaigns are rescheduled automatically.
