from datetime import date, timedelta
import json
import os
import re
from typing import Any, Dict, List, Optional

from app.airport_codes import extract_iata_pair, iata_to_icao
from app.llm_client import ask_llm
from app.retrieval import retrieve_context
from app.route_volume import get_route_volume_with_cache, summarize_route_volume
from app.ml_model import predict_route_score
from app.feature_builder import get_route_features

DEBUG_TRACE = os.getenv("DEBUG_TRACE", "0") == "1"


# =========================
# Agentic Workflow Schemas
# =========================

STEP1_OUTPUT_SCHEMA = {
    "market_summary": "string",
    "target_segments": ["string"],
    "seasonality": "string",
    "key_demand_drivers": ["string"],
    "assumptions": ["string"],
    "data_gaps": ["string"],
    "confidence": "High|Medium|Low",
}

STEP2_OUTPUT_SCHEMA = {
    "feasible_aircraft": ["string"],
    "frequency_suggestion": "string",
    "ops_constraints": ["string"],
    "notes": ["string"],
    "data_gaps": ["string"],
    "confidence": "High|Medium|Low",
}

STEP3_OUTPUT_SCHEMA = {
    "competition_summary": "string",
    "key_competitors": ["string"],
    "risk_flags": ["string"],
    "mitigations": ["string"],
    "data_gaps": ["string"],
    "confidence": "High|Medium|Low",
}

REQUIRED_TOP_KEYS = ["answer", "route_candidates", "assumptions", "data_needed", "next_steps"]
REQUIRED_ROUTE_KEYS = [
    "origin",
    "destination",
    "stage_length_category",
    "target_segment",
    "aircraft_fit",
    "suggested_frequency",
    "seasonality",
    "connectivity_role",
    "rationale",
    "risks",
    "confidence",
    "iata_code_confidence",
]


# =========================
# Agentic Workflow Prompts
# =========================

STEP1_MARKET_PROMPT = """
You are an Airline Network Planning Copilot.
Task: Produce a market brief for the proposed route(s) mentioned by the user.

Rules:
- Use retrieved context if relevant.
- Only analyze the route(s) explicitly requested by the user. Do not propose additional routes unless the user asks for alternatives.
- If data is missing, make explicit assumptions and list data gaps.
- Return ONLY valid JSON (no markdown, no commentary).

Output JSON schema:
{schema}
"""

STEP2_FLEET_PROMPT = """
You are an Airline Network Planning Copilot.
Task: Evaluate fleet/ops feasibility and suggest aircraft and frequency.

Rules:
- Use the Step1 market brief plus retrieved context.
- Be explicit about operational constraints and data gaps.
- Return ONLY valid JSON.

Output JSON schema:
{schema}
"""

STEP3_COMPETITION_PROMPT = """
You are an Airline Network Planning Copilot.
Task: Scan competition landscape and risks (competitive, execution, slot/regulatory, yield dilution).

Rules:
- Use Step1 + Step2 outputs and retrieved context.
- If you lack data, state data gaps.
- Return ONLY valid JSON.

Output JSON schema:
{schema}
"""

STEP4_SYNTHESIS_PROMPT = """
You are an Airline Network Planning Copilot.

Task: Synthesize Step1/2/3 outputs into the FINAL response object with keys:
- answer (string)
- route_candidates (list of objects)
- assumptions (list of strings)
- data_needed (list of strings)
- next_steps (list of strings)

You MUST create route_candidates objects that are fully populated.

For EACH route_candidate, you MUST populate ALL of these fields with non-empty values:
- origin, destination
- stage_length_category
- target_segment
- aircraft_fit
- suggested_frequency
- seasonality
- connectivity_role
- rationale
- risks (list with at least 3 items unless truly no risks)
- confidence
- iata_code_confidence

Hard rules:
1) Return ONLY valid JSON. No markdown, no extra text.
2) If unsure about any airport IATA code, set it to "UNKNOWN" and add an item to data_needed to verify.
3) Keep route_candidates <= {max_candidates}.

Retrieved Context:
{context}

Step1_market_brief:
{step1}

Step2_fleet_ops_check:
{step2}

Step3_competition_risk_scan:
{step3}

ML Route Viability Score:
{ml_score}

Interpretation:
- Closer to 1.0 = historically similar to viable routes
- Closer to 0.0 = historically similar to weak routes
- Use this as a supporting signal only, not the sole decision factor.

Incorporate the ML result naturally into the final recommendation.
"""


# =========================
# JSON helpers
# =========================

def _extract_json_object(text: str) -> str:
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return text
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def _ensure_list(x: Any) -> List[Any]:
    if isinstance(x, list):
        return x
    if x is None:
        return []
    return [x]


def _is_valid_iata(code: Any) -> bool:
    return isinstance(code, str) and bool(re.fullmatch(r"[A-Z]{3}", code))


def _parse_json_dict(raw_text: str) -> Dict[str, Any]:
    candidate = _extract_json_object(raw_text)
    obj = json.loads(candidate)
    if not isinstance(obj, dict):
        raise ValueError("Parsed JSON is not an object/dict.")
    return obj


def _repair_json_with_llm(raw_text: str, schema_hint: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    schema_hint = schema_hint or {
        "top_level_keys": REQUIRED_TOP_KEYS,
        "route_candidate_keys": REQUIRED_ROUTE_KEYS,
    }

    repair_prompt = f"""
You will be given text that is intended to be JSON but may be invalid.
Return ONLY valid JSON (no markdown, no commentary).

Target schema hint (for structure only):
{json.dumps(schema_hint, ensure_ascii=False)}

Text to repair:
{raw_text}
""".strip()

    repaired_text = ask_llm(
        user_message="Fix the JSON and output ONLY valid JSON.",
        system_prompt=repair_prompt,
    ).strip()

    return _parse_json_dict(repaired_text)


def _normalize_response(obj: Dict[str, Any], max_candidates: int = 3) -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    out["answer"] = str(obj.get("answer", "")).strip()
    out["assumptions"] = [str(x).strip() for x in _ensure_list(obj.get("assumptions")) if str(x).strip()]
    out["data_needed"] = [str(x).strip() for x in _ensure_list(obj.get("data_needed")) if str(x).strip()]
    out["next_steps"] = [str(x).strip() for x in _ensure_list(obj.get("next_steps")) if str(x).strip()]

    rc = obj.get("route_candidates", [])
    if not isinstance(rc, list):
        rc = []

    normalized_rc: List[Dict[str, Any]] = []

    for item in rc[:max_candidates]:
        if not isinstance(item, dict):
            continue

        cand: Dict[str, Any] = {}
        for k in REQUIRED_ROUTE_KEYS:
            cand[k] = item.get(k, "")

        cand["origin"] = str(cand["origin"]).strip().upper()
        cand["destination"] = str(cand["destination"]).strip().upper()

        for k in [
            "aircraft_fit",
            "stage_length_category",
            "target_segment",
            "suggested_frequency",
            "seasonality",
            "connectivity_role",
            "rationale",
        ]:
            cand[k] = str(cand.get(k, "")).strip()

        cand["risks"] = [str(x).strip() for x in _ensure_list(cand.get("risks")) if str(x).strip()]

        conf = str(cand.get("confidence", "")).strip().capitalize()
        cand["confidence"] = conf if conf in ["High", "Medium", "Low"] else "Medium"

        iata_conf = str(cand.get("iata_code_confidence", "")).strip().capitalize()
        if iata_conf in ["High", "Medium", "Low"]:
            cand["iata_code_confidence"] = iata_conf
        else:
            if _is_valid_iata(cand["origin"]) and _is_valid_iata(cand["destination"]) and cand["origin"] != "UNKNOWN" and cand["destination"] != "UNKNOWN":
                cand["iata_code_confidence"] = "High"
            else:
                cand["iata_code_confidence"] = "Low"

        if not _is_valid_iata(cand["origin"]):
            cand["origin"] = "UNKNOWN"
            out["data_needed"].append("Verify correct IATA code for origin airport.")
            cand["iata_code_confidence"] = "Low"

        if not _is_valid_iata(cand["destination"]):
            cand["destination"] = "UNKNOWN"
            out["data_needed"].append("Verify correct IATA code for destination airport.")
            cand["iata_code_confidence"] = "Low"

        normalized_rc.append(cand)

    out["route_candidates"] = normalized_rc
    out["data_needed"] = list(dict.fromkeys(out["data_needed"]))
    return out


# =========================
# Agent step runner
# =========================

def run_step(
    system_prompt: str,
    user_message: str,
    context: str,
    extra_payload: Optional[Dict[str, Any]] = None,
    schema_hint: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    extra_payload = extra_payload or {}
    schema_hint = schema_hint or {}

    step_input = {
        "user_message": user_message,
        "retrieved_context": context,
        **extra_payload,
    }

    raw = ask_llm(
        user_message=json.dumps(step_input, ensure_ascii=False),
        system_prompt=system_prompt,
    ).strip()

    try:
        return _parse_json_dict(raw)
    except Exception:
        return _repair_json_with_llm(raw, schema_hint=schema_hint or {"type": "object"})


def step1_market_brief(user_message: str, retrieved_context: str) -> Dict[str, Any]:
    prompt = STEP1_MARKET_PROMPT.format(schema=json.dumps(STEP1_OUTPUT_SCHEMA, ensure_ascii=False))
    return run_step(prompt, user_message, retrieved_context, schema_hint=STEP1_OUTPUT_SCHEMA)


def step2_fleet_ops_check(user_message: str, retrieved_context: str, market_brief: Dict[str, Any]) -> Dict[str, Any]:
    prompt = STEP2_FLEET_PROMPT.format(schema=json.dumps(STEP2_OUTPUT_SCHEMA, ensure_ascii=False))
    return run_step(prompt, user_message, retrieved_context, extra_payload={"market_brief": market_brief}, schema_hint=STEP2_OUTPUT_SCHEMA)


def step3_competition_risk_scan(
    user_message: str,
    retrieved_context: str,
    market_brief: Dict[str, Any],
    fleet_ops_check: Dict[str, Any],
) -> Dict[str, Any]:
    prompt = STEP3_COMPETITION_PROMPT.format(schema=json.dumps(STEP3_OUTPUT_SCHEMA, ensure_ascii=False))
    return run_step(
        prompt,
        user_message,
        retrieved_context,
        extra_payload={"market_brief": market_brief, "fleet_ops_check": fleet_ops_check},
        schema_hint=STEP3_OUTPUT_SCHEMA,
    )


def step4_synthesize_final_response(
    user_message: str,
    retrieved_context: str,
    market_brief: Dict[str, Any],
    fleet_ops_check: Dict[str, Any],
    competition_risk_scan: Dict[str, Any],
    ml_score: Optional[float] = None,
    max_candidates: int = 3,
) -> Dict[str, Any]:
    
    prompt = STEP4_SYNTHESIS_PROMPT.format(
        context=retrieved_context,
        step1=json.dumps(market_brief, ensure_ascii=False),
        step2=json.dumps(fleet_ops_check, ensure_ascii=False),
        step3=json.dumps(competition_risk_scan, ensure_ascii=False),
        ml_score=ml_score,
        max_candidates=max_candidates,
    )

    return run_step(
        prompt,
        user_message,
        retrieved_context,
        schema_hint={"top_level_keys": REQUIRED_TOP_KEYS, "route_candidate_keys": REQUIRED_ROUTE_KEYS},
    )


def chat_service(user_message: str, max_candidates: int = 3) -> Dict[str, Any]:
    retrieved_context = retrieve_context(user_message) or ""

    # ---- OpenSky context (optional) ----
    opensky_context = ""
    try:
        pair = extract_iata_pair(user_message)
        if pair:
            origin_iata, dest_iata = pair
            origin_icao = iata_to_icao(origin_iata)
            dest_icao = iata_to_icao(dest_iata)

            if origin_icao and dest_icao:
                end_d = date.today() - timedelta(days=1)
                start_d = end_d - timedelta(days=6)

                summary = get_route_volume_with_cache(
                    origin_icao=origin_icao,
                    dest_icao=dest_icao,
                    start_date=start_d.isoformat(),
                    end_date=end_d.isoformat(),
                )
                opensky_context = summarize_route_volume(summary) or ""
    except Exception:
        # swallow OpenSky errors to avoid breaking chat
        opensky_context = ""

    full_context = "\n".join([x for x in [retrieved_context.strip(), opensky_context.strip()] if x]).strip()

    market = step1_market_brief(user_message, full_context)
    fleet = step2_fleet_ops_check(user_message, full_context, market)
    comp = step3_competition_risk_scan(user_message, full_context, market, fleet)

    ml_score = None
    ml_score = None
    route_features = {}

    try:
        origin_iata, dest_iata = pair
        route_features = get_route_features(origin_iata, dest_iata)

        print("ROUTE FEATURES:")
        print(route_features)

        ml_score = predict_route_score(route_features)
        print("ML SCORE:", ml_score)

    except Exception as e:
        print("ML ERROR:", e)
        ml_score = None

    if DEBUG_TRACE:
        print("[DEBUG] STEP1 market:", json.dumps(market, ensure_ascii=False))
        print("[DEBUG] STEP2 fleet:", json.dumps(fleet, ensure_ascii=False))
        print("[DEBUG] STEP3 comp:", json.dumps(comp, ensure_ascii=False))

    final_obj = step4_synthesize_final_response(
        user_message=user_message,
        retrieved_context=full_context,
        market_brief=market,
        fleet_ops_check=fleet,
        competition_risk_scan=comp,
        ml_score=ml_score,
        max_candidates=max_candidates,
    )
    normalized = _normalize_response(final_obj, max_candidates=max_candidates)

    normalized["ml_score"] = ml_score
    normalized["ml_features"] = route_features

    return normalized