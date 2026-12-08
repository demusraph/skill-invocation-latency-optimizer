# ARCHITECTURE.md: Skill Invocation Latency Optimizer (SILO)

## 1. High-Level System Topology

SILO operates as a high-throughput middleware layer between the API Gateway and the Skill Execution Engine. It decouples request ingestion from execution via a JIT-compiled dependency graph and a priority-aware scheduling buffer.

```mermaid
graph TD
    Client[API Gateway / Client] --> Ingest[Ingestion Middleware]
    Ingest --> Graph[JIT Dependency Analyzer]
    Graph --> Queue[Dynamic Priority Scheduler]
    Queue --> Worker[Execution Worker Pool]
    Worker --> DB[(SQLite / WAL Mode)]
    Worker --> Metrics[Resource Cost Monitor]
    Metrics --> Graph
    Dashboard[Tailwind Dashboard] --> DB
```

## 2. Tech Stack Rationale

*   **Python 3.11+ (Core):** Utilizes `TaskGroup` for structured concurrency and `typing.Self` for fluent API design.
*   **Pydantic v2 (Validation):** Core data interchange layer. Leveraging Rust-based validation for sub-millisecond schema enforcement on incoming skill payloads.
*   **FastAPI (Interface):** Asynchronous-first framework. Chosen for its native support for `uvicorn` and `httptools` performance.
*   **SQLite (Persistence):** Configured in `WAL` (Write-Ahead Logging) mode. Chosen for local-first, zero-latency state persistence of resource cost metrics without the overhead of a network-bound RDBMS.
*   **Tailwind CSS (UI):** Utility-first styling for the dashboard, ensuring minimal CSS payload and rapid iteration of observability metrics.
*   **NetworkX (Graph Analysis):** Bleeding-edge integration for real-time dependency resolution and topological sorting of skill chains.

## 3. Module & Directory Layout

```text
silo/
├── core/
│   ├── graph.py          # JIT Dependency Graph logic (NetworkX)
│   ├── scheduler.py      # Priority-queue implementation
│   └── metrics.py        # Resource cost calculation engine
├── api/
│   ├── routes.py         # FastAPI endpoints
│   └── schemas.py        # Pydantic v2 models
├── persistence/
│   ├── database.py       # SQLite connection pool (WAL mode)
│   └── repository.py     # CRUD operations for metrics
├── workers/
│   └── executor.py       # Async worker pool management
├── ui/
│   ├── templates/        # Jinja2 + Tailwind
│   └── static/           # Compiled CSS/JS
└── main.py               # Application entry point
```

## 4. Data Flow & Component Interaction Pipeline

1.  **Ingestion:** Requests are validated against `Pydantic` schemas. Metadata is extracted to identify skill dependencies.
2.  **JIT Analysis:** The `Graph` module constructs a Directed Acyclic Graph (DAG) of the requested skill chain. It calculates the "Critical Path" latency.
3.  **Scheduling:** The `Scheduler` assigns a dynamic priority score based on:
    *   `Resource Cost`: Current CPU/Memory footprint of the skill.
    *   `Dependency Depth`: Number of downstream blockers.
    *   `Deadline`: TTL of the request.
4.  **Execution:** The `Worker` pool pulls from the priority queue. Execution results are persisted to `SQLite` with high-precision timestamps.
5.  **Feedback Loop:** The `Metrics` monitor observes execution time vs. predicted cost, updating the `Graph` weights to optimize future scheduling (Reinforcement Learning light).

## 5. Security & Boundary Isolation

*   **Request Sandboxing:** All skill invocations are executed within an `asyncio` task boundary with strict `timeout` constraints to prevent resource exhaustion.
*   **Input Sanitization:** Pydantic v2 `Field` constraints enforce strict type and range validation, preventing injection attacks at the middleware layer.
*   **Database Isolation:** The `SQLite` interface uses parameterized queries exclusively. The database file is restricted to the application user with `0600` permissions.
*   **Rate Limiting:** Middleware-level token bucket algorithm implemented via `FastAPI` dependency injection to prevent cascading failures during spike events.
*   **Memory Safety:** Use of `weakref` for graph nodes to ensure the JIT analyzer does not leak memory during high-concurrency cycles.