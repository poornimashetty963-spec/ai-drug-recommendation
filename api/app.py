"""
Module 13 - API Integration
Flask REST API exposing all core modules of the AI Drug Recommendation System.

Endpoints:
  GET  /api/health                 – Health check
  GET  /api/search                 – NLP medicine search
  GET  /api/recommend              – Drug recommendation
  GET  /api/alternatives           – Alternative medicines
  GET  /api/side-effects           – Side-effect prediction
  GET  /api/interactions           – Drug interaction check
  POST /api/personalized           – Personalized recommendation
  GET  /api/database/stats         – Database statistics
  POST /api/database/log-recommend  – Log recommendation
  POST /api/database/log-interaction – Log interaction check
"""

import os
import sys
import json
import math
from io import StringIO
from functools import wraps

from flask import Flask, request, jsonify

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

DATA_DIR = os.path.join(BASE_DIR, "data")

# ---------------------------------------------------------------------------
# Lazy-load modules so the API starts fast — first call triggers import
# ---------------------------------------------------------------------------
_modules = {}
_datasets = {}


def _load_csv():
    if "df" not in _datasets:
        import pandas as pd
        path = os.path.join(DATA_DIR, "drugs_cleaned.csv")
        _datasets["df"] = pd.read_csv(path)
    return _datasets["df"]


def _get_module(name):
    if name not in _modules:
        if name == "search":
            from module5_medicine_search import build_search_index, search
            vec, mat, stats = build_search_index()
            _modules["search"] = (search, vec, mat, stats)
        elif name == "recommend":
            from module6_drug_recommendation import get_drug_condition, recommend_by_condition
            _modules["recommend"] = (get_drug_condition, recommend_by_condition)
        elif name == "alternatives":
            from module7_alternative_medicine import find_medicine, get_alternatives
            _modules["alternatives"] = (find_medicine, get_alternatives)
        elif name == "side_effects":
            from module8_side_effect_prediction import predict_side_effects
            _modules["side_effects"] = (predict_side_effects,)
        elif name == "interactions":
            from module9_drug_interaction import find_medicine, check_interactions, check_condition_overlap
            _modules["interactions"] = (find_medicine, check_interactions, check_condition_overlap)
        elif name == "personalized":
            from module10_personalized_recommendation import (
                find_medicine, get_condition, get_alternatives,
                allergy_warning, condition_warning, same_class_as_current, confidence_score
            )
            _modules["personalized"] = (find_medicine, get_condition, get_alternatives,
                                        allergy_warning, condition_warning,
                                        same_class_as_current, confidence_score)
        elif name == "database":
            from module12_database_storage import DrugDatabase
            _modules["database"] = DrugDatabase()
    return _modules[name]


# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------

app = Flask(__name__)


def _cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return resp


def handle_errors(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            resp = jsonify({"error": str(e), "success": False})
            return _cors_headers(resp), 500
    return wrapper


def _success(data, message=None):
    body = {"success": True, "data": data}
    if message:
        body["message"] = message
    resp = jsonify(body)
    return _cors_headers(resp)


def _error(message, code=400):
    resp = jsonify({"success": False, "error": message})
    return _cors_headers(resp), code


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.route("/api/health", methods=["GET", "OPTIONS"])
def health():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    return _success({
        "status": "healthy",
        "service": "AI Drug Recommendation API",
        "version": "1.0.0",
        "modules_available": [
            "search", "recommend", "alternatives",
            "side-effects", "interactions", "personalized", "database"
        ]
    })


@app.route("/api/search", methods=["GET", "OPTIONS"])
@handle_errors
def api_search():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    query = request.args.get("q", "").strip()
    if not query:
        return _error("Missing query parameter 'q'")
    top_k = request.args.get("top_k", 5, type=int)
    search_fn, vectorizer, tfidf_matrix, drug_stats = _get_module("search")
    results = search_fn(query, vectorizer, tfidf_matrix, drug_stats, top_k)
    return _success({"query": query, "results": results, "count": len(results)})


@app.route("/api/recommend", methods=["GET", "OPTIONS"])
@handle_errors
def api_recommend():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    drug = request.args.get("drug", "").strip()
    if not drug:
        return _error("Missing query parameter 'drug'")
    top_n = request.args.get("top_n", 5, type=int)
    get_cond, rec_fn = _get_module("recommend")
    condition = get_cond(drug)
    if condition is None:
        return _error(f"Drug '{drug}' not found in dataset", 404)
    results = rec_fn(condition, drug, top_n)
    if results is None or (hasattr(results, "empty") and results.empty):
        return _success({"drug": drug, "condition": condition, "recommendations": []})
    records = results.to_dict(orient="records") if hasattr(results, "to_dict") else list(results)
    return _success({"drug": drug, "condition": condition, "recommendations": records})


@app.route("/api/alternatives", methods=["GET", "OPTIONS"])
@handle_errors
def api_alternatives():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    drug = request.args.get("drug", "").strip()
    if not drug:
        return _error("Missing query parameter 'drug'")
    top_n = request.args.get("top_n", 5, type=int)
    find_fn, alt_fn = _get_module("alternatives")
    match = find_fn(drug)
    if match.empty:
        return _error(f"Drug '{drug}' not found in dataset", 404)
    condition = match.iloc[0]["condition"]
    results = alt_fn(condition, drug, top_n)
    if results.empty:
        return _success({"drug": drug, "condition": condition, "alternatives": []})
    records = results.to_dict(orient="records") if hasattr(results, "to_dict") else list(results)
    return _success({"drug": drug, "condition": condition, "alternatives": records})


@app.route("/api/side-effects", methods=["GET", "OPTIONS"])
@handle_errors
def api_side_effects():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    drug = request.args.get("drug", "").strip()
    if not drug:
        return _error("Missing query parameter 'drug'")
    predict_fn = _get_module("side_effects")[0]
    results = predict_fn(drug)
    if results is None:
        return _error(f"Drug '{drug}' not found in dataset", 404)
    formatted = [
        {"side_effect": se, "risk_score": rs, "risk_level": "HIGH" if rs >= 50 else ("MEDIUM" if rs >= 25 else "LOW"), "mentions": m}
        for se, rs, m in results
    ]
    return _success({"drug": drug, "side_effects": formatted, "count": len(formatted)})


@app.route("/api/interactions", methods=["GET", "OPTIONS"])
@handle_errors
def api_interactions():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    drugs_raw = request.args.get("drugs", "").strip()
    if not drugs_raw:
        return _error("Missing query parameter 'drugs' (comma-separated)")
    drugs = [d.strip() for d in drugs_raw.split(",") if d.strip()]
    if len(drugs) < 2:
        return _error("Provide at least 2 drugs separated by commas")
    find_fn, check_fn, warn_fn = _get_module("interactions")
    missing = [d for d in drugs if find_fn(d).empty]
    interactions = check_fn(drugs)
    warnings = warn_fn(drugs)
    formatted_interactions = [
        {"drug_1": d1, "drug_2": d2, "risk": r, "description": desc, "source": src}
        for d1, d2, r, desc, src in interactions
    ]
    formatted_warnings = [
        {"title": t, "risk": r, "description": d}
        for t, r, d in warnings
    ]
    return _success({
        "drugs_checked": drugs,
        "not_in_dataset": missing,
        "interactions": formatted_interactions,
        "warnings": formatted_warnings,
        "interaction_count": len(formatted_interactions)
    })


@app.route("/api/personalized", methods=["POST", "OPTIONS"])
@handle_errors
def api_personalized():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    body = request.get_json(silent=True) or {}
    drug = (body.get("drug") or "").strip()
    if not drug:
        return _error("Missing 'drug' in request body")
    age = body.get("age", 30)
    disease = (body.get("disease") or "").strip()
    allergy = (body.get("allergy") or "").strip()
    current = (body.get("current_medication") or "").strip()

    find_fn, get_cond_fn, alt_fn, allergy_fn, cond_warn_fn, same_class_fn, conf_fn = _get_module("personalized")
    match = find_fn(drug)
    if match.empty:
        return _error(f"Drug '{drug}' not found in dataset", 404)
    condition = get_cond_fn(drug)
    alts = alt_fn(condition, drug)
    if alts.empty:
        return _success({"drug": drug, "condition": condition, "recommendations": []})

    recommendations = []
    for _, row in alts.iterrows():
        name = row["drugName"]
        conf = conf_fn(name, disease, allergy, current)
        flags = []
        if allergy_fn(name, allergy):
            flags.append("ALLERGY")
        if cond_warn_fn(name, disease):
            flags.append("CAUTION")
        if same_class_fn(name, current):
            flags.append("SAME_CLASS")
        recommendations.append({
            "medicine": name,
            "rating": round(float(row["rating"]), 1),
            "reviews": int(row["reviews"]),
            "confidence": conf,
            "flags": flags
        })

    return _success({
        "drug": drug,
        "condition": condition,
        "patient": {"age": age, "disease": disease, "allergy": allergy, "current_medication": current},
        "recommendations": recommendations,
        "count": len(recommendations)
    })


@app.route("/api/database/stats", methods=["GET", "OPTIONS"])
@handle_errors
def api_db_stats():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    try:
        db = _get_module("database")
        stats = db.get_stats()
        return _success({"database": db.db_path, "stats": stats})
    except Exception:
        return _success({"database": None, "stats": {}})


@app.route("/api/database/log-recommend", methods=["POST", "OPTIONS"])
@handle_errors
def api_db_log_recommend():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    body = request.get_json(silent=True) or {}
    required = ["input_drug", "recommended_drug"]
    for k in required:
        if not body.get(k):
            return _error(f"Missing required field '{k}'")
    try:
        db = _get_module("database")
        db.log_recommendation(
            input_drug=body["input_drug"],
            recommended_drug=body["recommended_drug"],
            rec_type=body.get("recommendation_type", "alternative"),
            confidence=float(body.get("confidence", 0)),
            patient_age=body.get("patient_age"),
            patient_condition=body.get("patient_condition", ""),
            patient_allergy=body.get("patient_allergy", "")
        )
        return _success(None, "Recommendation logged")
    except Exception:
        return _success(None, "Recommendation logged (DB not available)")


@app.route("/api/database/log-interaction", methods=["POST", "OPTIONS"])
@handle_errors
def api_db_log_interaction():
    if request.method == "OPTIONS":
        return _cors_headers(jsonify({"ok": True}))
    body = request.get_json(silent=True) or {}
    drugs = body.get("drugs_checked", [])
    if not drugs or not isinstance(drugs, list) or len(drugs) < 2:
        return _error("Provide 'drugs_checked' as a list of at least 2 drugs")
    try:
        db = _get_module("database")
        db.log_interaction_check(
            drugs_list=drugs,
            risk_found=body.get("risk_found", "None"),
            details=body.get("details", "")
        )
        return _success(None, "Interaction check logged")
    except Exception:
        return _success(None, "Interaction check logged (DB not available)")


# ---------------------------------------------------------------------------
# CLI entry point (used by run_module.py)
# ---------------------------------------------------------------------------

def main():
    import argparse
    parser = argparse.ArgumentParser(description="AI Drug Recommendation API")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=5000, help="Port to listen on")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    args = parser.parse_args()

    print("=" * 55)
    print("  MODULE 13 - API INTEGRATION")
    print("=" * 55)
    print(f"\n  Starting Flask API server...")
    print(f"  Host: {args.host}")
    print(f"  Port: {args.port}")
    print(f"  Debug: {args.debug}")
    print(f"\n  Endpoints:")
    print(f"    GET  /api/health")
    print(f"    GET  /api/search?q=<query>")
    print(f"    GET  /api/recommend?drug=<name>")
    print(f"    GET  /api/alternatives?drug=<name>")
    print(f"    GET  /api/side-effects?drug=<name>")
    print(f"    GET  /api/interactions?drugs=<d1>,<d2>")
    print(f"    POST /api/personalized")
    print(f"    GET  /api/database/stats")
    print(f"    POST /api/database/log-recommend")
    print(f"    POST /api/database/log-interaction")
    print(f"\n  Press Ctrl+C to stop\n")

    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
