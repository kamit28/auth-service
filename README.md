# 🔒 High-Throughput Authentication Microservice

A state-of-the-art, asynchronous, domain-driven authentication microservice built using **Python FastAPI**, **PostgreSQL**, and **Redis**. Designed to gracefully manage a baseline load of 25,000 requests/hour up to a peak load of **1,000,000 requests/hour (~277 requests/second)** with ultra-low latency guarantees.

---

## 🚀 Key Performance Indicators (KPIs)
* **Sustained Peak Load Capability:** 277 Requests Per Second (RPS).
* **Target Latency SLA:** `p50 < 15ms` | `p95 < 45ms` across critical token endpoints.
* **Compute Strategy:** Stateless horizontally auto-scaled containers on **Amazon EKS**.
* **Database Offloading:** Database reads bypassed via cryptographically signed JWT tokens; token invalidation offloaded entirely to memory via **Amazon ElastiCache (Redis)**.

---

## 📁 Repository Structure

The codebase is organized following a strict **Domain-Driven Layered Architecture (DDD)** to enforce clean separation of concerns and keep domains isolated.

```text
auth-microservice/
├── app/
│   ├── __init__.py
│   ├── config.py              # Central application settings (Pydantic)
│   ├── main.py                # Application entrypoint & global middleware
│   ├── core/                  # Core shared infrastructure components
│   │   ├── database.py        # Connections & pools (SQLAlchemy + Redis)
│   │   └── security.py        # Cryptographic tools (Bcrypt & JWT signing)
│   └── domains/               # Domain-driven boundaries
│       └── auth/
│           ├── __init__.py
│           ├── router.py      # HTTP routes & entry endpoints
│           ├── service.py     # Pure business logic workflows
│           ├── repository.py  # Abstraction layer for raw data queries
│           └── schemas.py     # Inbound/Outbound validation (Pydantic)
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Global fixtures (Mock DB/Redis harnesses)
│   ├── integration/           # HTTP API client-to-infrastructure tests
│   └── unit/                  # Isolated logic tests (Mock repository layers)
├── Dockerfile                 # Multi-stage optimized production build
├── docker-compose.yml         # Local environment stack composition orchestration
├── init.sql                   # Database table structure initialization
├── load_test.py               # Asynchronous stress tester using Locust (Python)
└── requirements.txt           # Main runtime production requirements
```

---

## 🛠️ Local Development & Quick Start

### 📋 Prerequisites
Ensure you have the following software installed locally:
* Docker & Docker Compose (v2.0+)
* Python 3.11+ (Optional, for running tests/load-testing outside containers)

### 🏗️ Spinning Up the Container Cluster
Run the following terminal command from the root project directory to launch the complete local ecosystem (FastAPI app, Postgres DB, and Redis caching network):

```bash
docker compose up --build
```

**What this script does automatically:**
1. Compiles the python code cleanly using a safe multi-stage builder step.
2. Initializes the Postgres table schemas instantly using `init.sql`.
3. Ensures health-checks for Redis and Postgres pass before launching application workers.
4. Exposes the interactive API documentation at: **`http://localhost:8000/docs`**

---

## 🔌 API Documentation Summary

### 1. `POST /api/v1/auth/register`
* **Purpose:** Registers a brand new user profile securely using native bytes-based Bcrypt.
* **Payload:**
  ```json
  {
    "email": "user@example.com",
    "password": "supersecurepassword123!"
  }
  ```
* **Success Response:** `201 Created`

### 2. `POST /api/v1/auth/login`
* **Purpose:** Validates credentials and returns an encrypted token for stateless authorization.
* **Payload:** Same as registration.
* **Success Response:** `200 OK`
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
    "token_type": "bearer"
  }
  ```

### 3. `POST /api/v1/auth/logout`
* **Purpose:** Immediate token revocation by extracting remaining lifespan and sending the hash directly to the Redis blocklist keyspace.
* **Header Requirement:** `Authorization: Bearer <your_token>`
* **Success Response:** `200 OK`

---

## 🧪 Comprehensive Quality Testing Matrix

The project includes an async testing suite targeting individual unit layers and functional integration end-points.

### Running Pytest Suites
Install test dependencies and run the tests:
```bash
pip install pytest pytest-asyncio aiosqlite httpx
pytest -v
```

### High-Volume Benchmarking (Locust)
To verify the application can easily reach the required **277 RPS** on your local machine, run the automated traffic generator script:

```bash
pip install locust
locust -f load_test.py --headless -u 100 -r 20 --run-time 1m --host http://localhost:8000
```
This spawns 100 concurrent virtual users at a rate of 20 users per second, bombarding endpoints for 1 minute to report connection performance and latency curves.

---

## 🚢 CI/CD & Production Deployment Standards

### 🧬 GitLab Pipeline Integration
Every commit pushed to the primary repository triggers a secure, 4-stage pipeline defined in `.gitlab-ci.yml`:
1. **Lint:** Enforces clean, standardized code layouts using `black` and `flake8`.
2. **Test:** Spins up temporary Docker test databases to execute unit and integration verification patterns.
3. **Build:** Assumes AWS IAM Roles via stateless **OIDC authentication** (no passwords stored in GitLab) and securely pushes runtime configurations directly into **Amazon ECR**.
4. **Deploy:** Executes a zero-downtime rolling update deployment on **Amazon EKS**, shifting active workloads seamlessly without system disruptions.

### ☸️ Kubernetes Capacity Boundaries (`deployment.yaml`)
To safely manage the 1 million requests peak workload overhead, the production containers are provisioned with:
* **HPA Constraints:** Auto-scales from 3 pods minimum up to 12 max replicas based on a **70% target CPU utilization threshold**.
* **Keep-Alive Configuration:** Configured at **65 seconds** to align with AWS Application Load Balancer thresholds, maximizing TCP socket recycling and minimizing TLS connection handshake strain during load spikes.
