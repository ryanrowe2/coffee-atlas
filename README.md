# Coffee Atlas

**Full-Stack Coffee Recommendation Application**

Coffee Atlas transforms customer preferences into personalized coffee recommendations using explainable ranking algorithms. Built with Python, Flask and SQLite, it integrates a responsive interface, signed webhooks, persistent recommendation records and a REST API.

Developed from an earlier coffee-quiz prototype, this independent application demonstrates an end-to-end recommendation workflow using a synthetic product catalog.

[![Python checks](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/workflows/ci.yml)

[Quick start](#quick-start) · [System architecture](#system-architecture) · [Recommendation algorithm](#recommendation-algorithm)

## Product Demonstration

### Discover your recommendations

Receive three ranked coffee recommendations with personalized explanations, transparent match scores and illustrative shopping cart links.

![Coffee Atlas recommendation results](docs/screenshots/recommendations-desktop.png)

### Share your preferences

Select your brewing method, roast, flavor notes, caffeine level, milk preference and coffee style.

![Coffee Atlas preference interface](docs/screenshots/preference-entry-desktop.png)

**Mobile experience:** [Preference form](docs/screenshots/preference-entry-mobile.png) · [Recommendation results](docs/screenshots/recommendations-mobile.png)

*November 11, 2026 demonstration captures. [Screenshot provenance](docs/screenshots/provenance.json) · [Latest browser validation](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/workflows/ci.yml)*

## Core Functionality

- **Recommendations:** Deterministic weighted ranking, caffeine eligibility and explainable selections.
- **User experience:** Responsive questionnaire and illustrated recommendation cards.
- **Backend:** REST endpoints, signed webhook ingestion, input validation and structured error handling.
- **Persistence:** Transaction-safe SQLite storage, idempotent submissions and versioned records.
- **Commerce:** Illustrative Shopify product and cart links.
- **Security:** HMAC verification, CSRF protection, restrictive CORS and content security policies.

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

## System Architecture

Coffee Atlas separates request handling, preference validation, recommendation logic, database persistence and presentation into modular components.

```mermaid
flowchart TD
    Browser["Browser Form"] -->|CSRF protection| Flask["Flask Application"]
    Webhook["Signed Webhook"] -->|HMAC verification| Flask
    Flask --> Validation["Preference Validation"]
    Validation --> Rank["Recommendation Engine"]
    Catalog["Validated JSON Catalog"] --> Rank
    Rank --> DB[("SQLite Database")]
    DB --> Results["Results Interface"]
    DB --> API["JSON API"]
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

The application binds exclusively to the loopback interface, loads the synthetic catalog and automatically initializes its SQLite database.

[Advanced configuration and operations](docs/quality-and-operations.md)

## Recommendation Algorithm

The recommendation engine calculates weighted preference matches against active, caffeine-compatible products.

| Preference | Match weight |
|---|---:|
| Roast level | 5 |
| Brewing method | 4 |
| Flavor notes | 3 per match |
| Caffeine level | 3 |
| Milk preference | 2 |
| Coffee style | 2 |

Validated preferences are scored against eligible products. The three highest-ranked products are returned, with case-insensitive titles and stable product identifiers resolving ties.

Zero-score recommendations are labeled exploratory. Free-text notes are excluded from scoring and persistence.

Saved records retain score breakdowns, explanations, a SHA-256 catalog digest and the algorithm version, preserving historical results across catalog updates.

[Recommendation engine source](app/recommendations.py)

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
    "flavor_notes": ["citrus", "fruity"],
    "caffeine_level": "regular"
  }'
```

Returns three ranked products with scores, explanations, score breakdowns and illustrative product links.

### Integrations

- **Typeform:** HMAC-SHA256 webhook verification, form validation and idempotent persistence, demonstrated using simulated submissions.
- **Shopify:** Illustrative product and cart permalinks using synthetic identifiers and the reserved `shop.example` domain.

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

### Certified results

| Passing tests | Application coverage | CI jobs passed |
|---:|---:|---:|
| 265 | 95.16% | 4/4 |

[Certified run](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions/runs/43185857273) · [Latest CI](https://github.com/ryanrowe2/coffee-recommendation-prototype/actions) · [Release acceptance](docs/release-acceptance.md) · [Maintenance history](docs/maintenance-verification-v1.0.3.md)

## Project Background

Originally conceived for an e-commerce storefront, Coffee Atlas uses synthetic product data to preserve commercial confidentiality. Proposed production extensions include native Shopify integration, AI-powered ranking, customer feedback and deployment infrastructure.

## Documentation

| Document | Contents |
|---|---|
| [Technical Case Study](docs/technical-case-study.md) | Business objectives and engineering decisions |
| [System Architecture](docs/architecture.md) | Components, data flows, API contracts and storage |
| [Original Project Scope](docs/original-scope-vs-prototype.md) | Prototype and proposed production architecture |
| [Quality and Operations](docs/quality-and-operations.md) | Configuration, security and operational requirements |
| [Release Acceptance](docs/release-acceptance.md) | Reproducible verification procedures |
| [Verification Evidence](docs/evidence) | Certification reports and recorded results |

**Usage:** Local demonstration with synthetic data. Public deployment requires additional authentication, privacy and infrastructure controls.
