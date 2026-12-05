# Coffee Atlas

**Full-Stack Coffee Recommendation Application**

Coffee Atlas helps online coffee shoppers narrow down their choices. A short questionnaire captures their tastes and brewing habits, then the application ranks a sample catalog of nine coffees and recommends three.

Built with Python, Flask and SQLite, Coffee Atlas connects the questionnaire, recommendation engine, saved results and Typeform-compatible webhook in a single application. It grew out of an earlier coffee-quiz prototype.

[![Python checks](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/workflows/ci.yml)

[Quick start](#quick-start) · [System architecture](#system-architecture) · [How recommendations work](#how-recommendations-work)

## Product Demonstration

### Discover your recommendations

See three ranked coffees, why each was selected and how its score was calculated.

![Coffee Atlas recommendation results](docs/screenshots/recommendations-desktop.png)

[View the expanded score breakdown](docs/screenshots/score-breakdown.png)

### Share your preferences

Choose your brewing method, roast, favorite flavors, caffeine level, milk preference and coffee style. Answer at least one question.

![Coffee Atlas preference interface](docs/screenshots/preference-entry-desktop.png)

**Mobile experience:** [Preference form](docs/screenshots/preference-entry-mobile.png) · [Recommendation results (decaf-only example)](docs/screenshots/recommendations-mobile.png)

## How Recommendations Work

Coffee Atlas first removes inactive products and coffees that do not satisfy the selected caffeine preference. It then adds points for each matching attribute and returns the three highest-scoring products.

### Example: a bright, citrusy decaf

The desktop results demonstration uses pour-over, light roast, citrus, decaf and bright style. Eight of the nine catalog products are active, and three of those are decaf.

| Coffee | Roast | Brew | Citrus | Caffeine | Style | Total |
|---|---:|---:|---:|---:|---:|---:|
| Mistline Decaf | 5 | 4 | 3 | 3 | 2 | **17** |
| Evening Decaf | 0 | 0 | 0 | 3 | 0 | **3** |
| Midnight Decaf | 0 | 0 | 0 | 3 | 0 | **3** |

Mistline Decaf matches all five selections. Evening Decaf and Midnight Decaf match only caffeine; alphabetical order places Evening second. Each result includes a readable explanation and the points awarded for its matching attributes.

### Scoring rules

| Preference | Points per match |
|---|---:|
| Roast | 5 |
| Brewing method | 4 |
| Flavor notes | 3 per distinct shared flavor |
| Caffeine | 3 |
| Milk preference | 2 |
| Coffee style | 2 |

An unanswered question adds no points. A selected caffeine level is also an eligibility requirement, so regular coffee cannot appear in a decaf shortlist. Ties are resolved by case-insensitive title and then product key. A product with no matching attributes is shown as an exploratory alternative.

The weights are fixed heuristics. The application saves each result with its point breakdown, algorithm version and catalog digest. Reopening a saved result displays the original recommendations even after the catalog changes.

[Coffee catalog](app/data/catalog.json) · [Ranking engine](app/recommendations.py)

## System Architecture

The browser questionnaire and signed webhook feed the same recommendation engine. The engine reads the coffee catalog and ranks eligible products. Flask saves submitted results in SQLite for the results page and API.

```mermaid
flowchart TD
    Browser[Coffee questionnaire] --> Flask[Flask backend]
    Webhook[Typeform-compatible webhook] --> Flask
    Client[JSON preview request] --> Flask
    Flask --> Prefs[Normalize preferences]
    Prefs --> Rank[Filter, score and rank]
    Catalog[Coffee catalog] --> Rank
    Rank --> DB[(SQLite: saved results)]
    DB --> Results[Results page]
    DB --> API[Saved-result API]
    Rank --> Preview[API preview: no save]
```

| Component | Responsibility |
|---|---|
| [`routes.py`](app/routes.py) | HTTP endpoints and request handling |
| [`preferences.py`](app/preferences.py) | Input validation and normalization |
| [`catalog.py`](app/catalog.py) | Product catalog validation |
| [`recommendations.py`](app/recommendations.py) | Ranking algorithms and explanations |
| [`storage.py`](app/storage.py) | Persistence and idempotency |
| [`security.py`](app/security.py) | Signature verification and CORS validation |
| [`config.py`](app/config.py) | Application configuration |

[Detailed architecture and data contracts](docs/architecture.md)

## Core Functionality

- **Recommendations:** The same preferences and catalog produce the same rankings. Caffeine requirements are applied before scoring.
- **Customer experience:** A responsive questionnaire and three illustrated product cards with a point-by-point explanation.
- **Backend:** A shared preference model handles browser submissions, signed Typeform payloads and JSON API requests.
- **Persistence:** SQLite transactions keep concurrent writes consistent. Retries of the same submission return its saved result, even after catalog edits.
- **Catalog:** Startup validation ensures at least three active products are available for each caffeine choice.
- **Integrations and security:** Signed webhooks, example Shopify cart links, CSRF protection, CORS and content security policies.

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, Flask, Waitress |
| Frontend | Jinja, HTML, CSS, JavaScript |
| Database | SQLite |
| Integrations | REST API, Typeform-compatible webhooks, Shopify-style cart links |
| Security | HMAC-SHA256, CSRF, CORS, Content Security Policy |
| Testing | pytest, Playwright, Coverage.py |
| Development & CI | Git, GitHub Actions, Ruff, Docker |

## API and Integrations

| Method | Endpoint | Function |
|---|---|---|
| GET | `/health` | Service health |
| GET | `/` | Preference questionnaire |
| POST | `/demo/submit` | Validate and save preferences |
| POST | `/typeform/webhook` | Process signed submissions |
| POST | `/api/recommendations/preview` | Generate recommendations without persistence |
| GET | `/api/recommendations/<response_id>` | Retrieve saved recommendations |
| GET | `/results/<response_id>` | Display personalized results |

### Example API request

```bash
curl -X POST http://127.0.0.1:5050/api/recommendations/preview \
  -H 'Content-Type: application/json' \
  -d '{
    "brew_method": "pour-over",
    "roast_level": "light",
    "flavor_notes": ["citrus"],
    "caffeine_level": "decaf",
    "style_preference": "bright"
  }'
```

The first recommendation in the response is Mistline Decaf. Here is an excerpt of its JSON object:

```json
{
  "rank": 1,
  "title": "Mistline Decaf",
  "score": 17,
  "score_breakdown": {
    "roast_level": 5,
    "brew_method": 4,
    "flavor_notes": 3,
    "caffeine_level": 3,
    "style_preference": 2
  }
}
```

The response also contains the other two ranked coffees, match explanations and example product links. The preview does not save a database record.

### Integrations

- **Typeform:** HMAC-SHA256 webhook verification, form validation and idempotent persistence, demonstrated using simulated submissions.
- **Shopify:** Illustrative product and cart permalinks using example identifiers and the reserved `shop.example` domain.

### Signed webhook demonstration

Stop any running application instance with `Ctrl+C`. From the repository root, activate the virtual environment in both terminals and use the same private signing secret.

In the first terminal, configure and restart the application:

```bash
export TYPEFORM_WEBHOOK_SECRET='example-local-secret-please-change-123'
export TYPEFORM_FORM_ID='DEMO_COFFEE_FORM'
python -m app
```

In the second terminal, send a signed sample submission:

```bash
export TYPEFORM_WEBHOOK_SECRET='example-local-secret-please-change-123'
python scripts/send_mock_webhook.py
```

For PowerShell, configure environment variables using `$env:TYPEFORM_WEBHOOK_SECRET='...'` and `$env:TYPEFORM_FORM_ID='...'`.

The webhook verifies signatures before processing submissions. Equivalent retries preserve existing records; conflicting submissions return HTTP 409. An unconfigured webhook returns HTTP 503.

View sample results at `http://127.0.0.1:5050/results/sample-response-001`.

[API contracts](docs/architecture.md) · [Mock webhook sender](scripts/send_mock_webhook.py) · [Application routes](app/routes.py)

## Quick Start

**Prerequisites:** Python 3.11–3.13 and Git. No external service accounts or API keys are required.

### 1. Clone the repository

```bash
git clone https://github.com/ryanrowe2/coffee-recommendation-prototype.git
cd coffee-recommendation-prototype
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install and run

```bash
python -m pip install -e .
python -m app
```

### 4. Explore the application

Open **http://127.0.0.1:5050** and submit your coffee preferences.

The application binds exclusively to the loopback interface, loads the sample catalog and automatically initializes its SQLite database.

[Advanced configuration and operations](docs/quality-and-operations.md)

## Testing and Engineering Quality

Automated tests cover recommendation scoring, input validation, Flask endpoints, webhook security, SQLite transactions, responsive browser workflows and reproducible package installation. GitHub Actions runs Python 3.11–3.13 checks and Chromium browser verification.

### Run the tests

```bash
python -m pip install -e '.[dev]'
python -m playwright install chromium
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Complete, zero-skip release verification:

```bash
python scripts/verify_release.py
```

### Explainability revision certification

| Passing tests | Application coverage | CI jobs passed |
|---:|---:|---:|
| 270 | 95.45% | 4/4 |

[Certified run](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/runs/47492304850) · [Latest CI](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions) · [Release acceptance](docs/release-acceptance.md) · [Maintenance history](docs/maintenance-verification-v1.0.3.md)

## Project Background

The original Flask prototype accepted a coffee questionnaire, ranked three products and generated Shopify-style links. Coffee Atlas expands it into a standalone application with nine sample products, a responsive interface, shared scoring logic, durable recommendation records and automated tests. The earlier storefront integration plan is documented separately in [Original Project Scope](docs/original-scope-vs-prototype.md).

## Documentation

| Document | Contents |
|---|---|
| [Technical Case Study](docs/technical-case-study.md) | Business objectives and engineering decisions |
| [System Architecture](docs/architecture.md) | Components, data flows, API contracts and storage |
| [Original Project Scope](docs/original-scope-vs-prototype.md) | Prototype and proposed production architecture |
| [Quality and Operations](docs/quality-and-operations.md) | Configuration, security and operational requirements |
| [Release Acceptance](docs/release-acceptance.md) | Reproducible verification procedures |
| [Verification Evidence](docs/evidence) | Certification reports and recorded results |

**Usage:** Local demonstration using a sample catalog. Public deployment requires additional authentication, privacy and infrastructure controls.
