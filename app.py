"""
nsclc/app.py
Flask REST API for NSCLC molecular biomarker processing.

Endpoints
---------
GET  /api/patients              - All 100 patients (summary fields)
GET  /api/patients/<id>         - Single patient full record
GET  /api/stats                 - Cohort-level statistics
GET  /api/classify              - Classify a custom biomarker profile (query params)
POST /api/classify              - Classify via JSON body
GET  /api/patients/filter       - Filter by marker, stage, histology, sex
"""

from flask import Flask, jsonify, request, abort, render_template
from data_generator import PATIENTS, classify

app = Flask(__name__)

# Allow UI browser requests
@app.after_request
def add_cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return r

# ── helpers ──────────────────────────────────────────────────────────────────

def _patient_summary(p):
    return {k: p[k] for k in (
        "patient_id", "age", "sex", "histology", "stage",
        "classification", "therapy", "confidence_pct"
    )}


def _freq(iterable):
    """Return {value: count} dict sorted by count desc."""
    counts = {}
    for v in iterable:
        counts[v] = counts.get(v, 0) + 1
    return dict(sorted(counts.items(), key=lambda x: -x[1]))


# ── routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api")
def api_info():
    return jsonify({
        "service": "NSCLC Biomarker API",
        "version": "1.0",
        "endpoints": [
            "GET  /api/patients",
            "GET  /api/patients/<patient_id>",
            "GET  /api/patients/filter?egfr=&alk=&kras=&pdl1=&stage=&histology=&sex=",
            "GET  /api/stats",
            "GET  /api/classify?egfr=&alk=&kras=&pdl1=&other=",
            "POST /api/classify  (JSON body)",
        ]
    })


# 1. All patients (summary)
@app.route("/api/patients", methods=["GET"])
def get_patients():
    page     = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 20))
    start    = (page - 1) * per_page
    end      = start + per_page
    subset   = PATIENTS[start:end]
    return jsonify({
        "total":    len(PATIENTS),
        "page":     page,
        "per_page": per_page,
        "patients": [_patient_summary(p) for p in subset],
    })


# 3. Filter  (must be registered BEFORE the <patient_id> wildcard)
@app.route("/api/patients/filter", methods=["GET"])
def filter_patients():
    filters = {
        "egfr":          request.args.get("egfr"),
        "alk":           request.args.get("alk"),
        "kras":          request.args.get("kras"),
        "pdl1":          request.args.get("pdl1"),
        "other_markers": request.args.get("other"),
        "stage":         request.args.get("stage"),
        "histology":     request.args.get("histology"),
        "sex":           request.args.get("sex"),
        "classification":request.args.get("classification"),
    }
    result = []
    for p in PATIENTS:
        match = True
        for field, val in filters.items():
            if val and val.lower() not in str(p.get(field, "")).lower():
                match = False
                break
        if match:
            result.append(_patient_summary(p))
    return jsonify({"count": len(result), "patients": result})


# 2. Single patient  (wildcard — must follow /filter)
@app.route("/api/patients/<patient_id>", methods=["GET"])
def get_patient(patient_id):
    for p in PATIENTS:
        if p["patient_id"].upper() == patient_id.upper():
            return jsonify(p)
    abort(404, description=f"Patient {patient_id} not found.")


# 4. Cohort statistics
@app.route("/api/stats", methods=["GET"])
def stats():
    ages   = [p["age"]       for p in PATIENTS]
    tmbs   = [p["tmb_score"] for p in PATIENTS]
    confs  = [p["confidence_pct"] for p in PATIENTS]

    def avg(lst): return round(sum(lst) / len(lst), 1)
    def pct(n):   return round(n / len(PATIENTS) * 100, 1)

    classifications = _freq(p["classification"] for p in PATIENTS)
    driver_pos = sum(1 for p in PATIENTS if p["classification"] != "No actionable driver")

    return jsonify({
        "cohort_size": len(PATIENTS),
        "demographics": {
            "age": {
                "mean":   avg(ages),
                "min":    min(ages),
                "max":    max(ages),
            },
            "sex":             _freq(p["sex"]             for p in PATIENTS),
            "smoking_status":  _freq(p["smoking_status"]  for p in PATIENTS),
        },
        "histology":    _freq(p["histology"] for p in PATIENTS),
        "stage":        _freq(p["stage"]     for p in PATIENTS),
        "biomarkers": {
            "egfr":          _freq(p["egfr"]          for p in PATIENTS),
            "alk":           _freq(p["alk"]            for p in PATIENTS),
            "kras":          _freq(p["kras"]           for p in PATIENTS),
            "pdl1":          _freq(p["pdl1"]           for p in PATIENTS),
            "other_markers": _freq(p["other_markers"]  for p in PATIENTS),
        },
        "classifications": classifications,
        "driver_positivity_rate_pct": pct(driver_pos),
        "tmb": {
            "mean": avg(tmbs),
            "min":  round(min(tmbs), 1),
            "max":  round(max(tmbs), 1),
        },
        "mean_confidence_pct": avg(confs),
    })


# 5. Classify (GET)
@app.route("/api/classify", methods=["GET"])
def classify_get():
    egfr  = request.args.get("egfr",  "None")
    alk   = request.args.get("alk",   "None")
    kras  = request.args.get("kras",  "None")
    pdl1  = request.args.get("pdl1",  "Negative (<1%)")
    other = request.args.get("other", "None")
    classification, therapy, confidence = classify(egfr, alk, kras, pdl1, other)
    return jsonify({
        "input":          {"egfr": egfr, "alk": alk, "kras": kras, "pdl1": pdl1, "other": other},
        "classification": classification,
        "therapy":        therapy,
        "confidence_pct": confidence,
    })


# 6. Classify (POST)
@app.route("/api/classify", methods=["POST"])
def classify_post():
    body  = request.get_json(force=True) or {}
    egfr  = body.get("egfr",  "None")
    alk   = body.get("alk",   "None")
    kras  = body.get("kras",  "None")
    pdl1  = body.get("pdl1",  "Negative (<1%)")
    other = body.get("other", "None")
    classification, therapy, confidence = classify(egfr, alk, kras, pdl1, other)
    return jsonify({
        "input":          {"egfr": egfr, "alk": alk, "kras": kras, "pdl1": pdl1, "other": other},
        "classification": classification,
        "therapy":        therapy,
        "confidence_pct": confidence,
    }), 200


# ── error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e)}), 404


@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e)}), 400gi


if __name__ == "__main__":
    app.run(debug=True, port=5000)
