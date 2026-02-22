# 🔒 Security Documentation

## BankMind AI Suite — Security Framework

---

## 1. Authentication

### JWT Token Authentication

All API endpoints (except `/health` and `/`) require a valid JWT token.

**Token Structure:**
```json
{
  "sub": "user_id",
  "role": "analyst",
  "permissions": ["agents:read", "agents:execute"],
  "exp": 1703980800,
  "iat": 1703977200,
  "jti": "unique-token-id"
}
```

**Token Configuration:**
| Parameter | Default | Description |
|-----------|---------|-------------|
| Algorithm | HS256 | HMAC with SHA-256 |
| Expiration | 60 min | Token validity period |
| Secret Key | env var | Must be set via `JWT_SECRET_KEY` |

### Token Generation

```bash
POST /auth/token?username=analyst&role=analyst
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "role": "analyst"
}
```

### Token Usage

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/agents/risk/analyze
```

---

## 2. Role-Based Access Control (RBAC)

### Roles

| Role | Description |
|------|-------------|
| `admin` | Full system access, user management |
| `risk_manager` | Risk, Fraud, and Reporting agents |
| `analyst` | Risk, Fraud, Operations, Market agents |
| `compliance_officer` | Reporting agent, compliance data |
| `auditor` | Read-only access, Reporting agent |
| `viewer` | Dashboard read-only |

### Permission Matrix

| Permission | Admin | Risk Mgr | Analyst | Compliance | Auditor | Viewer |
|-----------|-------|----------|---------|------------|---------|--------|
| agents:read | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| agents:write | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| agents:execute | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| agents:manage | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| reports:read | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| reports:export | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ |
| models:train | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| audit:read | ✅ | ❌ | ❌ | ✅ | ✅ | ❌ |
| config:manage | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |

### Agent Access Control

| Agent | Admin | Risk Mgr | Analyst | Compliance | Auditor | Viewer |
|-------|-------|----------|---------|------------|---------|--------|
| Risk | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Fraud | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Reporting | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ |
| Strategy | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Operations | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Market | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |

---

## 3. Data Encryption

### At Rest (Fernet Symmetric Encryption)

- Algorithm: Fernet (AES-128-CBC + HMAC-SHA256)
- Key management: Environment variable `ENCRYPTION_KEY`
- Key generation: `EncryptionManager.generate_key()`

### In Transit

- All API communication over HTTPS/TLS
- Internal service communication within Docker/K8s network

### Password Hashing

- Algorithm: PBKDF2-SHA256
- Salt: Random 16-byte salt per password
- Iterations: 100,000

---

## 4. Audit Trail

### What is Logged

| Event Type | Details |
|-----------|---------|
| API Requests | Path, method, status, duration, IP |
| Agent executions | Agent type, task ID, status, duration |
| Authentication | Login, logout, token generation, failures |
| Data access | Table name, operation, row count |
| Configuration | Changes to settings or roles |

### Audit Entry Structure

```json
{
  "audit_id": "uuid",
  "timestamp": "ISO-8601",
  "action": "agent_execution",
  "resource_type": "risk_intelligence",
  "resource_id": "task-123",
  "user_id": "analyst_1",
  "ip_address": "192.168.1.100",
  "status": "success",
  "details": { "duration_ms": 145.5 }
}
```

### Compliance Features

- **Immutable entries** — Audit entries cannot be modified after creation
- **Export capability** — Export as JSON for regulatory submission
- **Filterable** — Query by user, action, date range, resource
- **Timestamped** — UTC timestamps on all entries

---

## 5. Security Best Practices

### Environment Variables

All secrets must be set via environment variables. Never commit secrets:

```bash
# .env (never commit this file)
JWT_SECRET_KEY=<strong-random-key>
ENCRYPTION_KEY=<generated-fernet-key>
POSTGRES_PASSWORD=<strong-password>
```

### API Security

- **CORS** — Configurable allowed origins
- **Rate Limiting** — Configurable per-endpoint
- **Input Validation** — Pydantic schemas on all endpoints
- **Error Handling** — No sensitive data in error responses

### Production Checklist

- [ ] Change all default passwords
- [ ] Generate strong JWT secret key
- [ ] Generate encryption key using `EncryptionManager.generate_key()`
- [ ] Enable HTTPS/TLS
- [ ] Restrict CORS origins
- [ ] Enable audit logging
- [ ] Set up log rotation
- [ ] Configure database connection pooling
- [ ] Enable network segmentation (K8s network policies)
- [ ] Regular security dependency scanning
