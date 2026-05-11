# Airline Network Copilot

AI-assisted decision support system for airline network planning and route evaluation.

Built with FastAPI, structured LLM workflows, machine learning route screening, SQL validation layers, and aviation-specific planning logic.

---

## 1. Project Overview

Airline Network Copilot explores how Large Language Models (LLMs) and Machine Learning (ML) can support structured airline network planning decisions.

The system combines:

- Aviation-specific prompt engineering
- Sequential multi-step LLM workflows
- ML-based route viability screening
- Automatic feature generation
- Local structured data retrieval (JSON + SQL)
- Optional external aviation data integration (OpenSky)
- Strict JSON schema enforcement

The goal is to simulate how a network planning analyst evaluates new routes in a disciplined, transparent, and assumption-driven workflow.

The system is designed to support analysts rather than replace them.

---

## 2. Why This Project?

Airline network planning requires combining multiple layers of decision-making:

- O&D demand logic and seasonality
- Competitive landscape
- Fleet feasibility and operational constraints
- Hub connectivity strategy
- Regulatory and operational risks
- Revenue and cargo considerations

This project explores whether AI-assisted workflows can improve consistency, transparency, and speed in early-stage route evaluation.

Unlike a generic chatbot, the system uses:

- Structured reasoning steps
- Data retrieval
- SQL validation
- ML-based route screening
- Schema-controlled outputs

to generate more realistic planning recommendations.

---

## 3. System Architecture

```text
User Query
    ↓
FastAPI API Layer
    ↓
Service Layer (Sequential AI Workflow)
    ↓
Retrieval Layer (JSON + SQL + OpenSky)
    ↓
Feature Builder
    ↓
ML Route Screening Model
    ↓
LLM Structured Synthesis
    ↓
Structured JSON Output
```

---

## 4. Sequential AI Workflow

### Step 1 — Market Brief

Evaluates:

- Demand drivers
- Target segments
- Seasonality
- Assumptions
- Data gaps

### Step 2 — Fleet & Operations Check

Evaluates:

- Aircraft feasibility
- Frequency recommendation
- Operational constraints
- Hub connectivity logic
- Slot and routing risks

### Step 3 — Competition & Risk Scan

Evaluates:

- Competitive landscape
- Strategic positioning
- Risk factors
- Mitigation logic
- Regulatory considerations

### Step 4 — ML Route Screening

The system automatically:

- Extracts the requested route
- Generates route-level features
- Runs ML-based viability prediction
- Produces route viability score

Example generated features:

```json
{
  "total_passengers": 80133,
  "avg_seats_per_flight": 266.8,
  "total_departures": 360,
  "carrier_count": 1,
  "avg_distance": 7351
}
```

Example ML output:

```json
{
  "ml_score": 0.91,
  "ml_signal": "High Viability"
}
```

The ML model acts as a supporting signal rather than the sole decision-maker.

### Step 5 — Final Structured Synthesis

Outputs strict JSON with:

- `answer`
- `route_candidates`
- `assumptions`
- `data_needed`
- `next_steps`
- `ml_score`
- `ml_features`

Each route candidate includes:

- Market rationale
- Fleet fit
- Frequency recommendation
- Connectivity role
- Risks
- Confidence level
- IATA validation confidence

---

## 5. Machine Learning Module

The ML module provides route-level viability screening.

Current implementation:

- Logistic Regression classifier
- Route-level feature engineering
- Historical route pattern learning
- Automatic feature lookup
- Probability-based viability scoring

Features currently include:

- Total passengers
- Average seats per flight
- Total departures
- Carrier count
- Average route distance

The model is integrated directly into the AI workflow through the backend service layer.

---

## 6. Data Layer

### 6.1 JSON-Based Retrieval

Located in:

```text
backend/data/
```

Includes:

- `airport_profiles.json`
- `fleet_specs.json`
- `competition_snapshot.json`

Used for lightweight RAG-style retrieval.

### 6.2 SQL Database

Located at:

```text
backend/data/network.db
```

Used for:

- IATA ↔ ICAO mapping
- Airport validation
- Route validation

The SQL layer reduces hallucination risk and improves realism compared to pure prompting.

### 6.3 Route Feature Dataset

Located at:

```text
backend/data/route_features.csv
```

Used for:

- ML feature lookup
- Route-level inference
- Viability scoring

### 6.4 OpenSky Integration

Files:

- `opensky_client.py`
- `route_volume.py`

Functionality:

- Retrieves recent flight activity
- Generates route-level movement summaries
- Adds real-world operational signals
- Includes local caching

OpenSky failures do not break the main workflow.

---

## 7. Schema Enforcement & Robustness

The system enforces structured outputs through:

- Required top-level key validation
- Route candidate schema validation
- IATA format validation
- Automatic fallback JSON repair
- Output normalization

If airport codes are uncertain:

- The system returns `"UNKNOWN"`
- A clarification item is added to `data_needed`

---

## 8. Backend Structure

All backend code lives in:

```text
backend/app/
```

Key files:

| File | Purpose |
|---|---|
| `main.py` | FastAPI entry point |
| `service.py` | Sequential orchestration logic |
| `ml_model.py` | ML inference module |
| `feature_builder.py` | Automatic feature generation |
| `retrieval.py` | Retrieval logic |
| `llm_client.py` | OpenAI API wrapper |
| `opensky_client.py` | External aviation API integration |
| `route_volume.py` | Route traffic summarization |
| `airport_codes.py` | SQL IATA/ICAO validation |

---

## 9. Tech Stack

- Python
- FastAPI
- SQLite
- OpenAI API
- Scikit-learn
- Pandas
- Pydantic
- JSON retrieval
- OpenSky API
- Local caching

---

## 10. Example Output

```json
{
  "answer": "Conditionally yes — but only as a measured, risk-managed entry.",
  "ml_score": 0.91,
  "ml_features": {
    "total_passengers": 80133,
    "avg_seats_per_flight": 266.8,
    "total_departures": 360,
    "carrier_count": 1,
    "avg_distance": 7351
  },
  "route_candidates": [
    {
      "origin": "DFW",
      "destination": "PVG",
      "stage_length_category": "Ultra-long-haul",
      "target_segment": "Premium-led corporate + cargo",
      "aircraft_fit": "B787-9",
      "suggested_frequency": "4–5x weekly",
      "confidence": "Medium"
    }
  ]
}
```

---

## 11. How to Run Locally

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Create Environment File

Create:

```text
backend/.env
```

Add:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o
OPENSKY_CLIENT_ID=your_client_id
OPENSKY_CLIENT_SECRET=your_secret
DEBUG_TRACE=0
```

Make sure `.env` is excluded via `.gitignore`.

### Start the API

```bash
uvicorn app.main:app --reload --port 8000
```

### Open Swagger UI

```text
http://127.0.0.1:8000/docs
```

---

## 12. Engineering Design Highlights

- Sequential AI workflow
- ML-assisted route screening
- Automatic feature generation
- Structured schema enforcement
- SQL validation layer
- Retrieval-augmented reasoning
- Optional external tool integration
- Assumption transparency
- Risk-aware recommendations

---

## 13. Future Improvements

Planned enhancements include:

- Hub connectivity scoring
- Bank structure simulation
- Competition snapshot expansion
- Real-world O&D proxy integration
- Scenario simulation mode
- Route comparison mode
- Explainable ML signals
- Power BI visualization dashboard
- Multi-route portfolio optimization