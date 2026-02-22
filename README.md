# 🏦 BankMind AI Suite

## Open-Source Multi-Agent Banking Intelligence System

<p align="center">
  <strong>Production-ready • Modular • Scalable • Compliant-ready • Secure</strong>
</p>

---

## 🌟 Overview

BankMind AI Suite is a **production-grade, open-source, multi-agent AI system** designed for banking institutions. It provides comprehensive financial intelligence through six specialized AI agents orchestrated by a central engine.

### Key Capabilities

| Agent | Capabilities |
|-------|-------------|
| 🛡️ **Risk Intelligence** | Credit scoring, portfolio VaR/CVaR, stress testing, Monte Carlo simulation |
| 🔍 **Fraud Detection** | Real-time scoring, behavior modeling, anomaly detection, transaction analysis |
| 📋 **Reporting & Compliance** | Basel III metrics, financial statements, audit-ready regulatory reports |
| 📈 **Strategy & Planning** | Capital optimization, growth modeling, scenario simulation |
| ⚙️ **Operations Intelligence** | KPI analysis, cost optimization, process performance benchmarking |
| 🎯 **Market Intelligence** | Customer segmentation, product profitability, demand forecasting |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Layer 5: Frontend                             │
│        Streamlit Dashboard │ React Frontend (Optional)          │
├─────────────────────────────────────────────────────────────────┤
│                    Layer 4: API Gateway                         │
│         FastAPI │ JWT Auth │ RBAC │ Rate Limiting │ Audit       │
├─────────────────────────────────────────────────────────────────┤
│                 Layer 3: Orchestration Engine                   │
│     Task Routing │ Workflow Chaining │ Load Balancing           │
│              Message Bus │ Priority Scheduling                  │
├────────┬────────┬────────┬────────┬────────┬───────────────────┤
│  Risk  │ Fraud  │Report  │Strategy│  Ops   │   Market          │
│ Agent  │ Agent  │ Agent  │ Agent  │ Agent  │   Agent           │
│        │        │        │        │        │                    │
│Credit  │Realtime│Basel   │Capital │KPI     │ Segment           │
│VaR/CVaR│Behavior│Reports │Growth  │Cost    │ Product           │
│Stress  │Anomaly │Audit   │Scenario│Process │ Forecast          │
│MonteCrl│Patterns│Metrics │Simul   │Automate│ CLV               │
├────────┴────────┴────────┴────────┴────────┴───────────────────┤
│                  Layer 1: Data Infrastructure                   │
│      ETL Pipeline │ Validation │ Synthetic Data │ Schema        │
│       PostgreSQL │ DuckDB │ Pandas │ Polars                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
bank_ai_suite/
├── core/                          # Core infrastructure
│   ├── orchestrator/              # Multi-agent orchestration engine
│   │   └── engine.py              # Task routing, workflows, scheduling
│   ├── messaging/                 # Inter-agent communication
│   │   └── message_bus.py         # Pub/sub event bus
│   ├── security/                  # Security infrastructure
│   │   ├── auth.py                # JWT authentication
│   │   ├── rbac.py                # Role-based access control
│   │   ├── encryption.py          # Data encryption (Fernet)
│   │   └── audit.py               # Comprehensive audit logging
│   └── config/                    # Configuration management
│       ├── settings.py            # Pydantic settings
│       └── constants.py           # Enums and constants
├── agents/                        # AI Agent modules
│   ├── base_agent.py              # Abstract base agent framework
│   ├── risk_agent/                # Risk Intelligence Agent
│   ├── fraud_agent/               # Fraud Detection Agent
│   ├── reporting_agent/           # Reporting & Compliance Agent
│   ├── strategy_agent/            # Strategy & Planning Agent
│   ├── operations_agent/          # Operations Intelligence Agent
│   └── market_agent/              # Market & Customer Intel Agent
├── data/                          # Data infrastructure
│   ├── ingestion/                 # ETL pipeline
│   ├── validation/                # Data quality engine
│   └── schemas/                   # Synthetic data generator
├── api_gateway/                   # FastAPI unified API
│   └── main.py                    # Routes, auth, middleware
├── frontend/                      # Streamlit dashboard
│   └── dashboard.py               # Executive dashboard
├── deployment/                    # Deployment configs
│   ├── docker/                    # Dockerfiles + Compose
│   ├── kubernetes/                # K8s manifests
│   └── ci_cd/                     # GitHub Actions
├── tests/                         # Test suite
│   ├── test_agents.py             # Agent unit tests
│   ├── test_orchestrator.py       # Orchestrator tests
│   ├── test_security.py           # Security tests
│   ├── test_data.py               # Data pipeline tests
│   └── test_config.py             # Configuration tests
└── docs/                          # Documentation
    ├── architecture.md            # Architecture diagram
    ├── security.md                # Security documentation
    └── compliance_mapping.md      # Regulatory compliance mapping
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Redis 7+

### Local Development

```bash
# Clone repository
git clone https://github.com/bankmind-ai/bank-ai-suite.git
cd bank-ai-suite

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run API server
uvicorn bank_ai_suite.api_gateway.main:app --reload --port 8000

# Run Dashboard (separate terminal)
streamlit run bank_ai_suite/frontend/dashboard.py

# Run tests
pytest tests/ -v
```

### Docker Compose

```bash
cd deployment/docker
docker-compose up -d

# API:       http://localhost:8000
# Dashboard: http://localhost:8501
# API Docs:  http://localhost:8000/docs
```

### Kubernetes

```bash
kubectl apply -f deployment/kubernetes/deployment.yaml
```

---

## 🔒 Security

| Feature | Implementation |
|---------|---------------|
| Authentication | JWT tokens with configurable expiration |
| Authorization | Role-Based Access Control (RBAC) with 6 roles |
| Encryption | Fernet symmetric encryption (at rest) |
| Audit Trail | Immutable, timestamped audit entries with export |
| Password Hashing | PBKDF2-SHA256 with salt |
| API Security | CORS, rate limiting, input validation |

### User Roles

| Role | Permissions |
|------|------------|
| `admin` | Full system access |
| `risk_manager` | Risk, Fraud, Reporting agents |
| `analyst` | Risk, Fraud, Operations, Market agents |
| `compliance_officer` | Reporting, Audit access |
| `auditor` | Read-only, Reporting agent |
| `viewer` | Dashboard read-only |

---

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | System info |
| `/health` | GET | Health check |
| `/metrics` | GET | Performance metrics |
| `/auth/token` | POST | Generate JWT token |
| `/agents/risk/analyze` | POST | Risk analysis |
| `/agents/fraud/detect` | POST | Fraud detection |
| `/agents/reporting/generate` | POST | Generate reports |
| `/agents/strategy/analyze` | POST | Strategy analysis |
| `/agents/operations/analyze` | POST | Operations analysis |
| `/agents/market/analyze` | POST | Market intelligence |

### Example Request

```bash
# Generate token
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/token?username=analyst&role=analyst" | jq -r '.access_token')

# Credit scoring
curl -X POST http://localhost:8000/agents/risk/analyze \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_type": "credit_scoring",
    "credit_input": {
      "customer_id": "CUST-001",
      "annual_income": 85000,
      "debt_to_income_ratio": 0.30,
      "credit_history_years": 12,
      "num_open_accounts": 4,
      "num_delinquencies": 0,
      "total_credit_limit": 50000,
      "current_balance": 15000,
      "employment_status": "employed"
    }
  }'
```

---

## 🏛️ Compliance

| Standard | Status | Coverage |
|----------|--------|----------|
| Basel III | ✅ Implemented | CAR, Tier 1, LCR, NSFR metrics |
| Basel II | ✅ Implemented | Risk-weighted assets, capital ratios |
| IFRS 9 | 🔲 Planned | Expected credit loss models |
| SOX | ✅ Partial | Audit trail, access controls |

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=bank_ai_suite --cov-report=html

# Run specific test module
pytest tests/test_agents.py -v

# Run only fast tests
pytest tests/ -v -m "not slow"
```

---

## 📈 Development Phases

| Phase | Description | Status |
|-------|------------|--------|
| Phase 1 | Core infrastructure, config, security | ✅ Complete |
| Phase 2 | Risk + Fraud agents MVP | ✅ Complete |
| Phase 3 | Reporting & Compliance agent | ✅ Complete |
| Phase 4 | Strategy, Operations, Market agents | ✅ Complete |
| Phase 5 | Orchestration, API Gateway, Dashboard | ✅ Complete |
| Phase 6 | Docker, K8s, CI/CD deployment | ✅ Complete |
| Phase 7 | Production ML pipelines, drift monitoring | 🔲 Planned |

---

## 🛠️ Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Language** | Python 3.11+ |
| **API** | FastAPI, Uvicorn |
| **ML** | Scikit-learn, XGBoost, LightGBM, SHAP, Prophet |
| **Data** | Pandas, Polars, DuckDB, PostgreSQL |
| **Security** | python-jose (JWT), cryptography (Fernet), passlib |
| **Queue** | Celery, Redis |
| **Frontend** | Streamlit |
| **DevOps** | Docker, Kubernetes, GitHub Actions |
| **Testing** | pytest, pytest-asyncio, pytest-cov |

---

## 📜 License

MIT License — Free for commercial and personal use.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

<p align="center">
  <strong>🏦 BankMind AI Suite</strong><br>
  <em>Open-Source Multi-Agent Banking Intelligence System</em><br>
  Built for banks. Powered by AI. Open for all.
</p>
