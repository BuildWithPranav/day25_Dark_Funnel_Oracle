# 🔮 Dark Funnel Oracle

> **A production-grade B2B intent data agent that de-anonymizes website visitors by IP, identifies buying committee contacts, scores purchase urgency from page behavior, and delivers Slack sales signals with pre-written outreach — in real time.**

---

## 📸 Overview

80% of B2B buyers research your product anonymously before ever filling a form. Dark Funnel Oracle intercepts that invisible traffic — resolving company identity from raw IP addresses, detecting pain points from the pages visited, identifying who the buyers are, and pushing a prioritized signal to your sales team with a ready-to-send email draft.

What 6sense charges $50K/year for. Built in one day.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              Your Website (server-side instrumentation)     │
│              POST /api/v1/hits — raw page hit events        │
└────────────────────────┬────────────────────────────────────┘
                         │ IP · path · session_id · referrer
┌────────────────────────▼────────────────────────────────────┐
│                DarkFunnelOracleService                      │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  1. EnrichmentProvider                               │   │
│  │     IP → Company resolution (name, domain,           │   │
│  │     industry, employee count, confidence score)      │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  2. Repository — upsert company visit                │   │
│  │     Tracks: visit_count_48h · total_minutes_estimate │   │
│  │     Rolling 48-hour behavioral fingerprint per co.   │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  3. PeopleProvider                                   │   │
│  │     Domain → BuyingCommittee (VP Sales, CTO,         │   │
│  │     Procurement, CFO — whoever holds the budget)     │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  4. DarkFunnelFlow (CrewAI Flow)                     │   │
│  │     classify_pain_point() — infers intent from paths │   │
│  │     /pricing → "vendor evaluation"                   │   │
│  │     /security → "compliance due diligence"           │   │
│  │     /case-studies → "proof of ROI"                   │   │
│  │     calculate_score() → urgency: low/medium/high/    │   │
│  │     critical (visits × time × confidence)            │   │
│  │     Builds: BuyingSignal + email subject/body        │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  5. OutboundProvider (Slack)                         │   │
│  │     Pushes signal: slack_summary + email draft       │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧠 How Pain Points Are Inferred

No LLM needed — deterministic URL path scoring:

| Path Visited | Inferred Pain |
|-------------|--------------|
| `/pricing` | Pricing pressure and vendor evaluation |
| `/security` | Security review and compliance due diligence |
| `/api` | Integration complexity and developer rollout |
| `/docs` | Implementation planning and technical validation |
| `/case-studies` | Proof of ROI and deployment confidence |

Multiple paths → Counter-based most-common pain wins.

---

## 📊 Urgency Scoring Formula

```
score = min(100, (visits_48h × 12.5) + (minutes_estimate × 1.1) + (confidence × 20))

critical  → score ≥ 85
high      → score ≥ 65
medium    → score ≥ 40
low       → score < 40
```

---

## 💬 Sample Signal Output

```
🔮 Dark Funnel Oracle — CRITICAL Signal

Company: Acme Corp (acmecorp.com)
Industry: SaaS / B2B Software | Employees: 200-500
Score: 91.3 | Urgency: CRITICAL

Pain Point: pricing pressure and vendor evaluation
Evidence:
• Acme Corp resolved from anonymous traffic with 94% confidence
• 6 high-intent visits in the last 48h
• Estimated 22.4 minutes of research across key assets
• Recent paths: /pricing, /pricing/enterprise, /case-studies, /api, /security

Buying Committee:
• Sarah Chen — VP of Sales
• Raj Patel — CTO
• Monica Williams — Head of Procurement

Email Draft:
Subject: Acme Corp: likely evaluating us for pricing pressure and vendor evaluation

Hi Sarah, noticed some strong research activity from Acme Corp across our pricing
and enterprise pages this week. Teams usually deep-dive there when they're 60-90
days from a vendor decision. Would a 20-min call this week make sense?
```

---

## 📁 Folder Structure

```
dark-funnel-oracle/
├── app/
│   ├── api/routes.py             # FastAPI routes (/hits, /signals, /health)
│   ├── core/
│   │   ├── config.py             # Pydantic settings
│   │   └── logging.py            # Structured logging
│   ├── db/
│   │   ├── base.py               # SQLAlchemy base
│   │   └── session.py            # Async session factory
│   ├── flows/
│   │   └── dark_funnel_flow.py   # CrewAI Flow — signal generation
│   ├── models/
│   │   ├── schemas.py            # Pydantic models (PageHitIn, BuyingSignal, etc.)
│   │   └── tables.py             # SQLAlchemy ORM tables
│   ├── providers/
│   │   ├── base.py               # Abstract provider interfaces
│   │   ├── factory.py            # Provider factory (mock/real)
│   │   ├── mock.py               # Mock enrichment/people/outbound providers
│   │   └── slack.py              # Slack outbound provider
│   ├── services/
│   │   ├── oracle.py             # DarkFunnelOracleService — main orchestration
│   │   ├── scoring.py            # Pain point + urgency scoring engine
│   │   └── repository.py        # DB access layer
│   └── main.py                   # FastAPI app
├── tests/
│   └── test_api.py
├── scripts/
│   └── run_local.py              # Local demo runner
├── .env.example
├── docker-compose.yml
└── Dockerfile
```

---

## ⚡ Quick Start

### 1. Clone & Configure
```bash
git clone <repo-url>
cd dark-funnel-oracle
cp .env.example .env
# Add SLACK_WEBHOOK_URL
# Add real enrichment API keys for production (Clearbit/Apollo)
```

### 2. Run with Docker
```bash
docker-compose up --build
```

### 3. Run Locally
```bash
pip install -e .
uvicorn app.main:app --reload
```

### 4. Send a Page Hit
```bash
curl -X POST http://localhost:8000/api/v1/hits \
  -H "Content-Type: application/json" \
  -d '{
    "ip_address": "203.0.113.10",
    "path": "/pricing/enterprise",
    "session_id": "sess_abc123"
  }'
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/hits` | Ingest a page hit → resolve + score → signal |
| `GET` | `/api/v1/signals` | List all buying signals |
| `GET` | `/api/v1/signals/{id}` | Get specific signal |
| `GET` | `/health` | Health check |

---

## ⚙️ Configuration

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `SLACK_WEBHOOK_URL` | Signal delivery channel |
| `ENRICHMENT_PROVIDER` | `mock` (dev) or `clearbit`/`apollo` (prod) |
| `PEOPLE_PROVIDER` | `mock` (dev) or `apollo`/`hunter` (prod) |
| `SCORE_CRITICAL_THRESHOLD` | Score for CRITICAL urgency (default: 85) |
| `SCORE_HIGH_THRESHOLD` | Score for HIGH urgency (default: 65) |

---

## 🚀 Scaling Path

| Stage | Upgrade |
|-------|---------|
| **Now** | Mock providers + Slack delivery |
| **Production** | Wire Clearbit (IP enrichment) + Apollo (buying committee) |
| **Growth** | CRM push (HubSpot/Salesforce), email sequencer trigger |
| **Enterprise** | Custom intent topics, account scoring history, SDR routing rules |

---

## 📦 Built With

- **FastAPI** — REST API + page hit ingestion
- **CrewAI Flow** — Signal generation orchestration
- **Deterministic Scoring Engine** — Pain point classification + urgency scoring
- **PostgreSQL + SQLAlchemy Async** — Visit history + signal persistence
- **Slack Webhooks** — Real-time signal delivery
- **Pydantic v2** — Strictly typed models
- **Docker** — Reproducible deployment

---

*Day 25/27 — Built by Pranav | IIT Kharagpur · AI Automation Agency*