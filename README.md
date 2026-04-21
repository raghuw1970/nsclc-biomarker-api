# NSCLC Biomarker Flask API

A Flask REST API that processes molecular biomarker data for 100 synthetic
NSCLC patients and exposes classification, filtering, and cohort analytics.

## Setup

```bash
pip install flask
```

## Run

```bash
python app.py
# Server starts at http://localhost:5000
```

## Endpoints

### GET /
Service info and endpoint list.

### GET /api/patients
All 100 patients (summary fields). Supports pagination.
```
?page=1&per_page=20
```

### GET /api/patients/<patient_id>
Full record for a single patient by 8-character ID.
```
GET /api/patients/F111AC71
```

### GET /api/patients/filter
Filter cohort by any combination of fields (case-insensitive substring match).
```
?egfr=Exon 19 del
?kras=G12C
?stage=IVA
?histology=Adeno
?sex=Female
?classification=EGFR
?pdl1=High
?other=ROS1
```

### GET /api/stats
Cohort-level statistics: demographics, biomarker frequencies,
classification breakdown, TMB distribution, driver positivity rate.

### GET /api/classify
Classify a custom biomarker profile via query parameters.
```
?egfr=L858R&alk=None&kras=None&pdl1=High (>=50%)&other=None
```

### POST /api/classify
Same as GET classify but accepts a JSON body.
```json
{
  "egfr": "Exon 19 del",
  "alk": "None",
  "kras": "None",
  "pdl1": "Low (1-49%)",
  "other": "None"
}
```

## Biomarker values

| Field  | Valid values |
|--------|-------------|
| egfr   | None, Exon 19 del, L858R, T790M, Exon 20 ins |
| alk    | None, EML4-ALK, Other ALK |
| kras   | None, G12C, G12D, Other KRAS |
| pdl1   | Negative (<1%), Low (1-49%), High (>=50%) |
| other  | None, ROS1 fusion, MET exon 14, RET fusion |

## Sample cohort stats (seed=42)
- 100 patients, age 44–85, mean ~69
- 65% driver-positive
- Top classifications: No actionable driver (35%), EGFR sensitizing (18%),
  KRAS non-G12C (15%), KRAS G12C (12%)
