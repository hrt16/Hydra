# Edge AI Safety Intelligence Backend

An **offline, edge-first safety intelligence platform** written in Python. It fuses
live sensor data from an **Arduino Uno** (Serial) with live AI inference results
from a **mobile application** (WebSocket), retrieves relevant safety knowledge
using **RAG (ChromaDB)**, reasons about danger using a **local Gemma LLM (via
Ollama)**, and automatically triggers safety actions on the Arduino (e.g. buzzer)
when a dangerous situation is detected — all logged to SQLite for audit and
incident review.

This is a **backend-only** project (no frontend/UI).

---

## Architecture

```
Arduino UNO (Serial) ──┐
                        ├─▶ Fusion Engine ─▶ Event Detector ─▶ Memory Store
Mobile App (WebSocket) ─┘         │
                                   ▼
                          RAG Retrieval (ChromaDB)
                                   ▼
                            Prompt Builder
                                   ▼
                          Gemma LLM (via Ollama)
                                   ▼
                          JSON Validator
                                   ▼
                          Decision Engine
                                   ▼
                          Action Engine ─▶ Arduino Command (Serial)
                                   ▼
                          SQLite Incident Logger
```

## Folder Structure

```
backend/
├── main.py                    # FastAPI app entrypoint, wiring, lifespan
├── config/settings.py         # Centralized environment-based configuration
├── arduino/serial_manager.py  # Async Serial reader/writer with auto-reconnect
├── services/
│   ├── mobile_gateway.py      # WebSocket ingestion for mobile AI payloads
│   ├── pipeline.py            # Orchestration pipeline (the core loop)
│   ├── event_detector.py      # Gate deciding when full LLM reasoning is needed
│   ├── decision_engine.py     # Alert threshold + action decision logic
│   ├── action_engine.py       # Sends commands back to Arduino
│   └── api_routes.py          # REST endpoints (health, incidents, memory)
├── fusion/fusion_engine.py    # Multimodal sensor fusion + risk scoring
├── memory/memory_store.py     # Rolling short-term memory (incidents, trends)
├── rag/
│   ├── embeddings.py          # sentence-transformers embedding wrapper
│   ├── vector_store.py        # ChromaDB collection wrapper
│   ├── seed_documents.py      # Seed safety-knowledge documents
│   └── retriever.py           # Automatic query building + retrieval
├── prompts/prompt_builder.py  # Structured prompt construction (no raw JSON)
├── llm/
│   ├── ollama_client.py       # Async Ollama/Gemma client
│   └── response_validator.py  # JSON extraction + schema validation + retries
├── models/                    # Pydantic schemas for every data contract
├── database/                  # SQLAlchemy ORM models, session, repository
├── utils/                     # Logging (loguru), JSON helpers, risk math
├── tests/                     # pytest unit tests
├── requirements.txt
└── .env.example
```

---

## Prerequisites

1. **Python 3.12+**
2. **Ollama** installed and running locally: https://ollama.com
   ```bash
   ollama pull gemma3:4b
   # or: ollama pull gemma3:12b  (set OLLAMA_MODEL accordingly)
   ollama serve
   ```
3. An **Arduino Uno** connected via USB, running firmware that:
   - Prints one JSON object per line over Serial (matching the sensor schema
     in `models/arduino_models.py`), e.g.:
     ```json
     {"temperature_c": 42.5, "smoke_detected": true, "gas_detected": false, "motion_detected": true}
     ```
   - Reads JSON commands from Serial (e.g. `{"buzzer": true, "duration": 5000}`)
     and acts on them (e.g. sound a buzzer).
4. A **mobile app** capable of sending JSON frames to a WebSocket endpoint
   (matching the schema in `models/mobile_models.py`).

> **Note on first-run internet access:** the embedding model
> (`BAAI/bge-small-en-v1.5`) is downloaded from Hugging Face on first use and
> cached locally. Make sure the machine has internet access the first time you
> run the backend (or pre-download the model). After that, everything runs
> fully offline.

---

## Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env: set ARDUINO_SERIAL_PORT (e.g. COM3 on Windows, /dev/ttyUSB0 on Linux),
# OLLAMA_MODEL, and any other values for your setup.
```

## Running

```bash
python main.py
# or
uvicorn main:app --host 0.0.0.0 --port 8000
```

On startup, the backend will:
1. Initialize the SQLite database (creates tables if missing).
2. Seed the RAG knowledge base in ChromaDB (skipped if already populated).
3. Connect to the Arduino over Serial (auto-retries if the device isn't
   present yet — you can plug it in after starting).
4. Start the orchestration pipeline and expose the API.

## Key Endpoints

| Method | Path                          | Description                                  |
|--------|-------------------------------|-----------------------------------------------|
| WS     | `/ws/mobile`                  | Mobile app connects here to stream AI JSON    |
| GET    | `/health`                     | Backend + Arduino connection status           |
| GET    | `/status/memory`              | Current rolling memory snapshot (debug)       |
| GET    | `/incidents?limit=10`         | Recent logged incidents                       |
| GET    | `/incidents/{id}`             | A single incident's full detail               |
| POST   | `/incidents/{id}/resolve`     | Mark an incident as resolved                  |
| GET    | `/docs`                       | Interactive OpenAPI/Swagger docs              |

Example mobile WebSocket payload:
```json
{
  "device_id": "mobile-01",
  "fall_detected": true,
  "fall_confidence": 0.91,
  "person_detected": true,
  "person_count": 1,
  "motion_speed": 3.2
}
```

## Testing

```bash
pytest tests/ -v
```

Unit tests cover the Fusion Engine's risk scoring, LLM JSON extraction and
schema validation/coercion, and Decision Engine threshold logic. These run
fully offline with no Arduino, Ollama, or ChromaDB dependency required.

## Extending

- **New Arduino actions** (LED, relay, motor, display): stubs already exist
  in `services/action_engine.py` — extend `models/arduino_models.ArduinoCommand`
  and your Arduino firmware to match.
- **New knowledge documents**: add entries to `rag/seed_documents.py`, or
  build an ingestion script that calls `rag.vector_store.vector_store.add_documents(...)`.
- **Different LLM model/size**: change `OLLAMA_MODEL` in `.env` (e.g.
  `gemma3:12b` for higher reasoning quality at higher latency).
- **Risk tuning**: adjust `RISK_THRESHOLD_ALERT` / `RISK_THRESHOLD_CRITICAL`
  and the scoring logic in `fusion/fusion_engine.py`.
