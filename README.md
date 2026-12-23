# RDASHPHDIA-ELP Learning Intelligence Service

A FastAPI prototype that turns the Enterprise Learning Platform (ELP) portion of the RDASHPHDIA proposal into an executable learning-path service. It models learner skills, course requirements, learning events, compliance, and a group-level skill-priority field.

The proposal's “hybrid particles” are represented here as changing skill weights in a learner graph. Separate rule-based and adaptive recommenders provide overlapping recommendations; a weighted consensus selects a learning path and flags disagreements for manager review.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

The interactive API reference is available at `http://localhost:8080/docs`. To run the container instead, use `make build` followed by `make run`.

### Protect API routes with a bearer token

Generate a strong random token and set `API_AUTH_TOKEN` in the service environment (never commit the token to Git). For local development, for example:

```bash
export API_AUTH_TOKEN="replace-with-a-long-random-secret"
curl http://localhost:8080/api/v1/courses \\
  -H "Authorization: Bearer $API_AUTH_TOKEN"
```

The visual simulation has an optional password-style token field; it sends the token with API requests and does not save it to browser storage. Configure the same `API_AUTH_TOKEN` secret on the FastAPI host. If the environment variable is absent, authentication is disabled for development compatibility.

## API overview

All application routes are under `/api/v1`.

| Route | Purpose |
| --- | --- |
| `POST /learners` | Register a learner with current and role-required skills |
| `GET /learners/{learner_id}` | Read a learner's skill profile and completed courses |
| `POST /courses` | Add a course and the skills or roles it covers |
| `GET /courses` | List the course catalogue |
| `POST /events` | Record course completion or a skill assessment |
| `GET /learners/{learner_id}/skill-gaps` | Compare current skills with role targets |
| `GET /learners/{learner_id}/recommendations` | Compare rule-based and adaptive rankings, then return a consensus path |
| `GET /learners/{learner_id}/compliance` | List required training that is complete or outstanding |
| `GET /skills/field` | Summarize skill gaps and struggle rates across registered learners |
| `GET /health` | Check service availability |

`GET /api/v1/optimize?learner_id=...` remains as a deprecated alias for recommendations.

On service startup, a small general-purpose starter course catalogue is added if its entries are missing; it does not replace existing courses. Recommendations explain which learner skill gaps each course addresses, and suggest a focused practice plan when no catalogue course covers an open gap. This is a transparent heuristic based on the learner's entered skill scores and role targets, not a validated learning-outcome prediction.

## Example flow

Register a learner and a course:

```bash
curl -X POST http://localhost:8080/api/v1/learners \
  -H "Content-Type: application/json" \
  -d '{"learner_id":"learner-1","role":"analyst","skills":{"data-analysis":0.25},"required_skills":{"data-analysis":0.8}}'

curl -X POST http://localhost:8080/api/v1/courses \
  -H "Content-Type: application/json" \
  -d '{"course_id":"analysis-foundations","title":"Analysis Foundations","skills":["data-analysis"],"mandatory_for_all":false,"mandatory_for_roles":[]}'
```

Review the skill gap and recommendation, then record a completion event with the observed post-course skill score:

```bash
curl http://localhost:8080/api/v1/learners/learner-1/recommendations

curl -X POST http://localhost:8080/api/v1/events \
  -H "Content-Type: application/json" \
  -d '{"event_id":"event-1","learner_id":"learner-1","event_type":"course_completed","course_id":"analysis-foundations","skill_scores":{"data-analysis":0.7}}'
```

Event IDs are idempotent: a repeated event with the same ID and payload is acknowledged without applying its updates twice. Reusing an ID for a different event returns `409 Conflict`.

## Prototype boundaries

- Learners, courses, and events are stored in SQLite at `data/rdashphdia_elp.db` by default. Set `LEARNING_DATABASE_PATH` to choose another database file. Keep the service to one replica: this SQLite-backed implementation is not a multi-replica shared database, and concurrent multi-process writes are not a supported deployment mode.
- The “agents” are independent decision components in one API process. There is no external LLM, message broker, HRIS, or LMS integration.
- Optional shared bearer-token protection is available through the `API_AUTH_TOKEN` environment variable. When set, every `/api/v1/` route requires `Authorization: Bearer <token>`; `/health` remains public for service health checks. If `API_AUTH_TOKEN` is unset, API routes remain unauthenticated for local development, so configure a strong random token in the hosting provider's secret/environment settings before exposing the service. This is a single shared token, not per-user identity, role-based authorization, or encryption. Use synthetic data only; do not send real employee or other sensitive records to this prototype.
- The current recommendation engine is a transparent heuristic, not a trained or validated learning-outcome predictor. Its dashboard metrics are illustrative and do not establish learning gains.
- See [Learning-prediction validation protocol](docs/LEARNING_PREDICTION_VALIDATION.md) for the target definition, dataset contract, leakage-aware evaluation script, metrics, and deployment gates. No empirical validation claim is made until an approved dataset of observed outcomes is evaluated.

See [`docs/ELP_IMPLEMENTATION.md`](docs/ELP_IMPLEMENTATION.md) for the architecture mapping and [`docs/RDASHPHDIA.pdf`](docs/RDASHPHDIA.pdf) for the supplied proposal.


## Biomedical research simulator

The supplied proposal's biomedical concepts are exposed as a synthetic-data research simulator. The endpoints are:

- `GET /api/v1/biomedical/scenarios` lists the four scenario templates and their channel names.
- `POST /api/v1/biomedical/simulate` compares channel coverage and shows how a simulated channel failure affects coverage.

The scenarios cover redundant targeting and release cues with therapeutic or imaging payload channels; antigen and adjuvant coverage; membrane disruption and reactive oxygen channels; and agreement between optical and electrochemical readouts. Submit synthetic numeric scores from 0 to 1 only. Unknown channels and out-of-range scores are rejected. The biosensor scenario reports readout agreement and can suggest manual review when a readout is missing or disagrees; it never returns a diagnosis.

Example synthetic request:

```bash
curl -X POST http://localhost:8080/api/v1/biomedical/simulate \
  -H "Content-Type: application/json" \
  -d '{"scenario":"biosensor_diagnostics","signals":{"optical_readout":0.8,"electrochemical_readout":0.3},"threshold":0.5}'
```

These outputs are software demonstrations, not validated biological measurements, safety or efficacy estimates, clinical evidence, or treatment advice. The module does not accept patient records and does not persist simulator inputs. Keep all examples synthetic and conduct controlled validation before any biological use.


## Visual simulation and GitHub Pages

The browser simulation is published as a static page by `.github/workflows/pages.yml`. After the first workflow run, open **Settings → Pages** and ensure the build/deployment source is **GitHub Actions** if GitHub Pages has not already been configured.

Expected site URL:
`https://beloved12-ai.github.io/RDASHPHDIA-ELP/`

The simulation page includes a **FastAPI backend connection** panel. Enter the backend origin (for example `http://127.0.0.1:8080` for a local-only test) and choose **Test connection**. The panel checks `/health` and `/api/v1/courses`, and can also fetch recommendations for an optional learner ID. This panel does not convert the illustrative on-page metrics into API-calculated metrics.

### Connect the deployed page to FastAPI

GitHub Pages only hosts static files; it does not host the Python API. For remote access, deploy this FastAPI service to an HTTPS-capable host and enter that HTTPS origin in the page. Configure the backend environment variable `ALLOWED_ORIGINS` as a comma-separated list of allowed origins, including:

- `https://beloved12-ai.github.io`
- Any local development origin you use, such as `http://localhost:8000`

The application enables CORS for these defaults and any additional origins supplied through `ALLOWED_ORIGINS`. The service persists learner, course, and event records to SQLite. Configure `API_AUTH_TOKEN` to enable shared-token protection; without it, API routes are unauthenticated. There is no per-user authorization or encryption. Do not use real employee, learner, patient, or other sensitive records.

### Run and test locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

Open `rdashphdia-elp-visual-simulation.html` in a browser and enter `http://127.0.0.1:8080` in the FastAPI connection panel. A browser opened from a local file may still be subject to browser cross-origin rules; if needed, serve the HTML from a local static server. A local API address is only reachable from the same computer and cannot be used by visitors to the public GitHub Pages site.


### Free public FastAPI deployment on Render

The repository includes a `render.yaml` Blueprint for a free Render web service.

1. Sign in or create an account at https://render.com/.
2. Connect your GitHub account and authorize access to `beloved12-AI/RDASHPHDIA-ELP`.
3. Open https://dashboard.render.com/blueprints and choose **New Blueprint Instance** (or use Render's **New → Blueprint** flow).
4. Select this repository and its default branch. Render should detect `render.yaml`; review the service named `rdashphdia-elp-api` and deploy it on the **Free** plan.
5. Wait for the first deployment to finish. Open the service overview and copy the actual public `https://…onrender.com` URL shown by Render. Do not assume the URL until Render assigns/confirms it.
6. Test `https://YOUR-RENDER-URL/health`; it should return JSON such as `{"status":"ok"}`. Then test `https://YOUR-RENDER-URL/docs`.
7. Open the public GitHub Pages simulation, paste the Render service's HTTPS origin (without a trailing slash) into **FastAPI backend connection**, and select **Test connection**.

The Blueprint sets the service start command to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, uses `/health` as its health check, and allows the GitHub Pages origin through the `ALLOWED_ORIGINS` environment variable. The learning service stores records in `data/rdashphdia_elp.db` by default; set `LEARNING_DATABASE_PATH` if the host provides a durable mounted disk.

**Free-tier notes:** Render free web services sleep after 15 minutes without inbound traffic and may take about a minute to wake on the next request. The SQLite file survives an ordinary process restart only while the underlying filesystem is retained; Render free services have ephemeral storage, so a redeploy, restart, or instance replacement can still erase the database. Use a host-mounted persistent disk or a managed PostgreSQL database for durable hosted records. The service is intended for testing and hobby use, not production or sensitive data. See https://render.com/docs/free for current limits.


## Learning-prediction validation

The first proposed target is observed competency achievement within 30 days of prediction time. The repository includes an empty CSV schema template at `data/learning_outcomes_template.csv` and an evaluator at `scripts/validate_learning_predictions.py`. The evaluator compares logistic regression with a prior-probability baseline, uses learner-disjoint holdout data, and supports a stricter chronological holdout with `--time-aware`.

Run only with an approved dataset of real, observed outcomes:

```bash
python scripts/validate_learning_predictions.py --data /path/to/approved_learning_outcomes.csv --time-aware
```

The report is an offline evaluation, not a claim of causal learning impact or production readiness. See [the full protocol](docs/LEARNING_PREDICTION_VALIDATION.md). Never commit learner-level data to this repository.


## Live learning-prediction API (validation gated)

The API exposes `GET /api/v1/learning-prediction/status` and `POST /api/v1/learning-prediction/predict`. Serving fails closed with `503 VALIDATION_PENDING` until both an approved model artifact and an external-validation report are configured. Required environment variables:

- `LEARNING_PREDICTION_MODEL_PATH`: trusted joblib bundle containing `model` and `feature_columns`.
- `LEARNING_PREDICTION_VALIDATION_REPORT`: JSON report whose `status` is `approved_external_validation` and `validated_for_deployment` is `true`.

Do not set these variables for a candidate model or an offline-only report. The included evaluator deliberately sets `validated_for_deployment=false`; no empirical model or metrics are bundled. The API is therefore live and testable, but actual prediction serving remains disabled until real outcomes have been evaluated and the validation gate has been approved.
mkdir -p .github/workflows policy security/binary_audit
touch security/binary_audit/__init__.py

# After saving the 4 files above:
git add .github/workflows/binary-audit.yml policy/binary_audit.rego security/binary_audit/
git commit -m "Add Linux x86_64 ELF/Ghidra binary audit and OPA policy workflow"
git push origin main