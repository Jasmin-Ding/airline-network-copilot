# Airline Network Copilot

AI-powered decision support system for airline capacity and route planning.  
Built with FastAPI, structured LLM workflows, local SQL data, and aviation domain logic.

---

## 1. Project Overview

Airline Network Copilot explores how Large Language Models (LLMs) can assist structured airline network planning decisions.

The system combines:

- Aviation-specific prompt engineering
- Sequential multi-step LLM workflow
- Local structured data retrieval (JSON + SQL)
- Optional external aviation data integration (OpenSky)
- Strict JSON schema enforcement

The goal is to simulate how a network planning analyst would evaluate new routes in a disciplined, assumption-driven way.

---

## 2. Why This Project?

Airline network planning requires synthesizing:

- O&D demand logic and seasonality
- Competitive landscape
- Fleet feasibility and operational constraints
- Hub connectivity strategy
- Risk management and data gaps

This project explores whether an AI-driven workflow can assist early-stage route evaluation while maintaining transparency and structured outputs.

It supports disciplined, repeatable analysis rather than replacing analysts.

---

## 3. System Architecture

User  
→ FastAPI API Layer  
→ Service Layer (Sequential Agent Workflow)  
→ Retrieval Layer (JSON + SQL + optional OpenSky)  
→ LLM Client (OpenAI API)  
→ Structured JSON Output

---

## 4. Sequential Agent Workflow

### Step 1 – Market Brief

Evaluates:

- Demand drivers
- Target segments
- Seasonality
- Assumptions
- Data gaps

### Step 2 – Fleet & Operations Check

Evaluates:

- Aircraft feasibility
- Frequency suggestion
- Operational constraints
- Slot / gate risks

### Step 3 – Competition & Risk Scan

Evaluates:

- Competitive landscape
- Risk flags
- Mitigation logic
- Strategic positioning

### Step 4 – Final Structured Synthesis

Outputs strict JSON with:

- answer
- route_candidates
- assumptions
- data_needed
- next_steps

Each route candidate must include all required fields, including IATA validation.

---

## 5. Data Layer

### 5.1 JSON-Based Retrieval

Located in:

backend/data/

Includes:

- airport_profiles.json
- fleet_specs.json
- competition_snapshot.json

Used for lightweight RAG-style retrieval.

---

### 5.2 SQL Database (SQLite)

Located at:

backend/data/network.db

Used for:

- Airport IATA ↔ ICAO mapping
- Airport validation
- Route code validation

The SQL layer reduces hallucination risk and strengthens realism compared to pure prompting.

---

### 5.3 OpenSky Integration (Optional)

Files:

- opensky_client.py
- route_volume.py

Functionality:

- Retrieves recent departure traffic
- Provides route-level movement summaries
- Adds real-world signal to analysis
- Includes local caching to avoid repeated API calls

OpenSky failures do not break the main workflow.

---

## 6. Schema Enforcement & JSON Robustness

The system enforces structured outputs through:

- Required top-level key validation
- Required route_candidate field validation
- IATA format validation
- Automatic fallback JSON repair via secondary LLM call
- Output normalization

If an airport code is uncertain:

- The system returns "UNKNOWN"
- Adds a note to data_needed

---

## 7. Backend Structure

All backend code lives in:

backend/app/

Key files:

- main.py — FastAPI entry point
- service.py — Sequential orchestration logic
- prompts.py — Aviation-specific prompts
- schemas.py — Pydantic output schema
- retrieval.py — JSON retrieval logic
- llm_client.py — OpenAI client wrapper
- opensky_client.py — External API integration
- route_volume.py — Route traffic summarization
- airport_codes.py — SQL IATA/ICAO validation logic

---

## 8. Tech Stack

- Python
- FastAPI
- SQLite
- OpenAI API
- Pydantic
- JSON-based retrieval
- Optional OpenSky API
- Local caching

---

## 9. Example Output (Simplified)

{
"answer": "DFW–JFK is a high-frequency trunk route...",
"route_candidates": [
{
"origin": "DFW",
"destination": "JFK",
"stage_length_category": "Medium-haul",
"target_segment": "Corporate / premium-heavy",
"aircraft_fit": "Narrowbody (A321/B737)",
"suggested_frequency": "7–8x daily",
"seasonality": "Relatively stable year-round",
"connectivity_role": "Hub-to-hub trunk",
"rationale": "Strong O&D + connectivity logic...",
"risks": [
"Slot constraints",
"ATC delays",
"Competitive pressure"
],
"confidence": "Medium",
"iata_code_confidence": "High"
}
],
"assumptions": [],
"data_needed": [],
"next_steps": []
}

---

## 10. How to Run Locally

### Install Dependencies

pip install -r requirements.txt

### Create Environment File

Create:

backend/.env

Add:

OPENAI_API_KEY=your_api_key_here  
OPENAI_MODEL=gpt-4o  
OPENSKY_CLIENT_ID=your_client_id  
OPENSKY_CLIENT_SECRET=your_secret  
DEBUG_TRACE=0

Make sure .env is excluded via .gitignore.

### Start the API

uvicorn app.main:app --reload

### Open Swagger

http://127.0.0.1:8000/docs

---

## 10.1 Start the frontend (Terminal 2)

Open a second terminal, navigate to the same project folder, and activate the virtual environment again (Step 2). Then run: streamlit run app.py
You should see:
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
Your default browser should open the dashboard automatically. If not, visit http://localhost:8501 manually.

## 11. Engineering Design Highlights

- Sequential agent workflow
- Structured schema enforcement
- SQL validation layer
- Optional external tool integration
- Context-limited retrieval
- Local caching
- Assumption transparency

---

## 12. Future Improvements

- Add explicit stage-length classification thresholds
- Expand competition snapshot logic
- Integrate real-world O&D proxy datasets
- Add scenario simulation mode
- Add route comparison mode
- Build lightweight visualization dashboard
