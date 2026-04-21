# NSCLC Biomarker API

A Flask REST API and web UI for processing molecular biomarker data across a
synthetic cohort of 100 NSCLC patients. Supports classification, filtering,
and cohort-level analytics.

---

## Project structure

```
nsclc-biomarker-api/
├── app.py               # Flask application and all API routes
├── data_generator.py    # Synthetic patient data (100 patients, seed=42)
├── requirements.txt     # Python dependencies
├── README.md
└── templates/
    └── index.html       # Web UI (served at http://127.0.0.1:5000)
```

---

## Setup

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/nsclc-biomarker-api.git
cd nsclc-biomarker-api
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# Mac / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

---

## Run

```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

Then open **http://127.0.0.1:5000** in your browser.

> **Note:** Use `http://127.0.0.1:5000` rather than `http://localhost:5000`.
> On some machines (especially Windows) `localhost` does not resolve correctly
> and the browser will fail to connect even though Flask is running fine.
> If you open the UI and see "Could not connect to Flask server", check the
> BASE URL field in the bottom-left of the sidebar and change it to
> `http://127.0.0.1:5000`.

---

## Web UI

The dashboard at `http://127.0.0.1:5000` has four sections:

- **Dashboard** — cohort overview with live bar charts for classification
  breakdown, stage, histology, and PD-L1 expression pulled from `/api/stats`
- **Patient Cohort** — filterable table of all 100 patients; click any patient
  ID to open a full detail view
- **Classify** — form that posts a biomarker profile to `/api/classify` and
  displays the result with confidence score and therapy recommendations
- **API Reference** — interactive playground for all endpoints with
  syntax-highlighted JSON responses and response times

---

## API endpoints

### `GET /`
Serves the web UI.

### `GET /api/stats`
Full cohort statistics including demographics, biomarker frequencies,
classification breakdown, TMB distribution, and driver positivity rate.

### `GET /api/patients`
Paginated list of all 100 patients (summary fields).
```
?page=1&per_page=20
```

### `GET /api/patients/<patient_id>`
Full record for a single patient by 8-character ID.
```
GET /api/patients/F111AC71
```

### `GET /api/patients/filter`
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

### `GET /api/classify`
Classify a biomarker profile via query parameters.
```
?egfr=L858R&alk=None&kras=None&pdl1=High (>=50%)&other=None
```

### `POST /api/classify`
Classify a biomarker profile via JSON body.
```json
{
  "egfr": "Exon 19 del",
  "alk": "None",
  "kras": "None",
  "pdl1": "Low (1-49%)",
  "other": "None"
}
```

---

## Biomarker values

| Field  | Valid values |
|--------|-------------|
| egfr   | None, Exon 19 del, L858R, T790M, Exon 20 ins |
| alk    | None, EML4-ALK, Other ALK |
| kras   | None, G12C, G12D, Other KRAS |
| pdl1   | Negative (<1%), Low (1-49%), High (>=50%) |
| other  | None, ROS1 fusion, MET exon 14, RET fusion |

---

## Cohort summary (seed=42)

| Metric | Value |
|--------|-------|
| Total patients | 100 |
| Driver-positive | 65% |
| Top classification | No actionable driver (35%) |
| EGFR sensitizing | 18% |
| KRAS G12C | 12% |
| ALK-rearranged | 3% |
| Adenocarcinoma | 60% |
| Stage IV (A+B) | 65% |

---

## PyCharm + GitHub workflow

**Commit changes:**
- `Ctrl+K` (Windows/Linux) or `Cmd+K` (Mac) to open the commit dialog
- Write a short message, e.g. `"Fix base URL default to 127.0.0.1"`
- Click Commit

**Push to GitHub:**
- `Ctrl+Shift+K` to push your commits

**Pull latest changes:**
- `Ctrl+T` to pull from remote

**Generate an updated requirements.txt after installing new packages:**
```bash
pip freeze > requirements.txt
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| "Could not connect to Flask server" | Change BASE URL in UI sidebar to `http://127.0.0.1:5000` |
| `ModuleNotFoundError: flask` | Activate your venv and run `pip install -r requirements.txt` |
| `Address already in use` | Change port in `app.py` to `5001` and update the UI base URL |
| `TemplateNotFound: index.html` | Make sure `index.html` is inside a `templates/` subfolder |
| Git password authentication error | Use a Personal Access Token or SSH key instead of your password |
