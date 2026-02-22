# 🏗️ Architecture Documentation

## BankMind AI Suite — System Architecture

---

## 1. High-Level Architecture

The BankMind AI Suite follows a **5-layer microservices architecture** with event-driven communication:

```
                    ┌──────────────────────┐
                    │   External Clients   │
                    │  Web │ Mobile │ API  │
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │   Layer 5: Frontend   │
                    │  Streamlit Dashboard  │
                    │  (or React Frontend)  │
                    └──────────┬───────────┘
                               │ REST/WebSocket
                    ┌──────────▼───────────┐
                    │  Layer 4: API Gateway │
                    │                       │
                    │  ┌─────────────────┐  │
                    │  │  JWT Auth+RBAC  │  │
                    │  │  Rate Limiting  │  │
                    │  │  Audit Logging  │  │
                    │  │  CORS/Security  │  │
                    │  └─────────────────┘  │
                    └──────────┬───────────┘
                               │
          ┌────────────────────▼────────────────────┐
          │       Layer 3: Orchestration Engine      │
          │                                          │
          │  ┌──────────┐  ┌──────────┐  ┌────────┐│
          │  │  Task     │  │ Workflow │  │Priority││
          │  │  Router   │  │ Chainer  │  │Sched.  ││
          │  └──────────┘  └──────────┘  └────────┘│
          │  ┌──────────┐  ┌──────────┐            │
          │  │  Message  │  │  Load    │            │
          │  │   Bus     │  │ Balancer │            │
          │  └──────────┘  └──────────┘            │
          └───┬──────┬──────┬──────┬──────┬──────┬─┘
              │      │      │      │      │      │
         ┌────▼─┐┌───▼──┐┌──▼──┐┌──▼──┐┌──▼──┐┌─▼───┐
         │ Risk ││Fraud ││Rept ││Strat││ Ops ││Mkt  │
         │Agent ││Agent ││Agent││Agent││Agent││Agent│
         └──┬───┘└──┬───┘└──┬──┘└──┬──┘└──┬──┘└──┬──┘
            │       │       │      │      │      │
          ┌─▼───────▼───────▼──────▼──────▼──────▼─┐
          │        Layer 1: Data Infrastructure     │
          │                                         │
          │  ┌──────────┐  ┌──────────┐  ┌────────┐│
          │  │ ETL/     │  │ Data     │  │Schema  ││
          │  │ Ingest   │  │ Validate │  │Mapping ││
          │  └──────────┘  └──────────┘  └────────┘│
          │                                         │
          │  PostgreSQL │ DuckDB │ Pandas │ Polars  │
          └─────────────────────────────────────────┘
```

---

## 2. Agent Architecture

Each AI agent follows a standardized pattern:

```
┌─────────────────────────────────────┐
│            AI Agent                  │
├─────────────────────────────────────┤
│  ┌─────────────────────────────┐    │
│  │     FastAPI Endpoints       │    │
│  └──────────┬──────────────────┘    │
│             │                        │
│  ┌──────────▼──────────────────┐    │
│  │    Request Validation       │    │
│  │    (Pydantic Schemas)       │    │
│  └──────────┬──────────────────┘    │
│             │                        │
│  ┌──────────▼──────────────────┐    │
│  │    Processing Pipeline      │    │
│  │                              │    │
│  │  ┌──────┐  ┌──────────┐    │    │
│  │  │Model │  │ Business │    │    │
│  │  │Infer.│  │  Logic   │    │    │
│  │  └──────┘  └──────────┘    │    │
│  │                              │    │
│  │  ┌──────────────────────┐  │    │
│  │  │  Explainability      │  │    │
│  │  │  (SHAP / Feature     │  │    │
│  │  │   Importance)        │  │    │
│  │  └──────────────────────┘  │    │
│  └──────────┬──────────────────┘    │
│             │                        │
│  ┌──────────▼──────────────────┐    │
│  │    Response Builder         │    │
│  │    + Audit Logging          │    │
│  └─────────────────────────────┘    │
├─────────────────────────────────────┤
│  Metrics │ Health │ Lifecycle Mgmt  │
└─────────────────────────────────────┘
```

### Agent Lifecycle

1. **Registration** → Agent registers with the orchestrator
2. **Initialization** → Agent loads models & validates configuration
3. **Ready** → Agent receives and processes requests
4. **Monitoring** → Continuous health checks & metrics collection
5. **Shutdown** → Graceful resource cleanup

---

## 3. Data Flow

```
Data Sources → ETL Pipeline → Validation → Schema Mapping → Data Store
                                                                │
                                                    ┌───────────▼──────────┐
                                                    │   Agent Processing   │
                                                    ├──────────────────────┤
                                                    │ Model Inference      │
                                                    │ Business Rules       │
                                                    │ Explainability       │
                                                    │ Decision Logging     │
                                                    └───────────┬──────────┘
                                                                │
                                              Results → Audit → Response → Client
```

---

## 4. Communication Patterns

### Request-Reply (Synchronous)
- Client → API Gateway → Orchestrator → Agent → Response

### Pub/Sub (Asynchronous)
- Agent publishes event → Message Bus → Subscribed agents receive

### Workflow (Multi-Step)
- Orchestrator manages dependency resolution & parallel execution

---

## 5. Security Architecture

```
┌─────────────────────────────────────┐
│         Security Layers              │
├─────────────────────────────────────┤
│                                      │
│  ┌──────────────────────────────┐   │
│  │  1. Transport Security       │   │
│  │     HTTPS / TLS              │   │
│  └──────────────────────────────┘   │
│                                      │
│  ┌──────────────────────────────┐   │
│  │  2. Authentication           │   │
│  │     JWT Tokens               │   │
│  └──────────────────────────────┘   │
│                                      │
│  ┌──────────────────────────────┐   │
│  │  3. Authorization            │   │
│  │     RBAC (6 Roles)           │   │
│  │     Agent-level access       │   │
│  └──────────────────────────────┘   │
│                                      │
│  ┌──────────────────────────────┐   │
│  │  4. Data Encryption          │   │
│  │     Fernet (at rest)         │   │
│  │     TLS (in transit)         │   │
│  └──────────────────────────────┘   │
│                                      │
│  ┌──────────────────────────────┐   │
│  │  5. Audit & Compliance       │   │
│  │     Immutable audit trail    │   │
│  │     Decision logging         │   │
│  │     Compliance flags         │   │
│  └──────────────────────────────┘   │
│                                      │
└─────────────────────────────────────┘
```

---

## 6. Deployment Architecture

### Docker Compose (Development/Small Scale)

```
┌──────────────────────────────────────────┐
│              Docker Network               │
│                                           │
│  ┌─────────┐  ┌──────────┐  ┌────────┐  │
│  │  API     │  │Dashboard │  │ Celery │  │
│  │  :8000   │  │  :8501   │  │ Worker │  │
│  └────┬─────┘  └──────────┘  └───┬────┘  │
│       │                          │        │
│  ┌────▼────────────────────────▼──────┐  │
│  │       PostgreSQL    │    Redis      │  │
│  │        :5432        │    :6379      │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

### Kubernetes (Production)

```
┌─────────────────────────────────────────────┐
│              Kubernetes Cluster              │
│                                              │
│  ┌─────────────────────────────────┐        │
│  │        LoadBalancer              │        │
│  └──────────┬──────────────────────┘        │
│             │                                │
│  ┌──────────▼──────────────────────┐        │
│  │    API Pods (3 replicas)        │        │
│  │    HPA: 2-10 pods, 70% CPU     │        │
│  └──────────┬──────────────────────┘        │
│             │                                │
│  ┌──────────▼──────────────────────┐        │
│  │  Dashboard Pods (2 replicas)    │        │
│  └──────────┬──────────────────────┘        │
│             │                                │
│  ┌──────────▼──────────────────────┐        │
│  │  PostgreSQL StatefulSet         │        │
│  │  (20Gi PersistentVolume)        │        │
│  └─────────────────────────────────┘        │
│                                              │
│  ┌─────────────────────────────────┐        │
│  │  Redis Deployment               │        │
│  └─────────────────────────────────┘        │
└─────────────────────────────────────────────┘
```
