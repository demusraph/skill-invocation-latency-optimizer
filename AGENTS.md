# AGENTS.md: Skill Invocation Latency Optimizer (SILO)

## 1. Project Overview & Core Mission
The **Skill Invocation Latency Optimizer (SILO)** is a high-performance middleware engine designed to minimize the round-trip time (RTT) of LLM tool-calling sequences. The core mission is to reduce invocation overhead from O(n) to O(1) via asynchronous pre-fetching, speculative execution, and local caching of schema-validated function signatures.

## 2. Local PowerShell Commands
All automation must be executed via the project root. Agents must verify environment state before execution.

*   **Setup:** `.\scripts\init.ps1 -Environment dev` (Installs `poetry` dependencies, configures `pre-commit` hooks).
*   **Test:** `pytest tests/ --cov=silo --cov-report=term-missing` (Enforces 95% branch coverage).
*   **Run:** `python -m silo.main --config ./configs/prod.yaml` (Entry point for the latency engine).
*   **Lint:** `ruff check . && mypy silo/ --strict` (Strict static analysis and type checking).
*   **Clean:** `Remove-Item -Recurse -Force .pytest_cache, .mypy_cache, dist, build`

## 3. Engineering Invariants
*   **Zero-Placeholder Mandate:** No `TODO`, `FIXME`, or `pass` blocks allowed in production code. If a feature is incomplete, it must be explicitly raised as a `NotImplementedError` with a tracking issue reference.
*   **Typing Strictness:** Every function signature must include full PEP 484 type hints. Use `typing.Final`, `typing.Protocol`, and `typing.Generic` where applicable. No `Any` types allowed without explicit architectural justification.
*   **CRLF/LF Preservation:** All files must use `LF` line endings. Ensure `.gitattributes` is respected.
*   **Decoupling:** Business logic must remain agnostic of the transport layer (gRPC/REST). Dependency Injection (DI) is mandatory for all I/O-bound services.
*   **Error Handling:** No bare `except:` clauses. All exceptions must be caught by specific type and logged via the structured `silo.logger` module.

## 4. Self-Healing & Error Recovery Protocol
When an agent encounters a traceback or runtime failure:
1.  **Traceback Analysis:** Extract the stack trace and map it to the specific module in `silo/`.
2.  **State Inspection:** Run `python -m silo.debug --inspect` to dump the current state of the `InvocationRegistry`.
3.  **Hypothesis Generation:** Identify if the failure is a race condition (async/await mismatch), a schema mismatch (Pydantic validation error), or a network timeout.
4.  **Local Fix:** Apply a patch, write a regression test in `tests/regression/`, and verify via `pytest`.
5.  **Verification:** If the fix involves concurrency, run the stress test suite: `pytest tests/stress/test_latency_jitter.py`.

## 5. Definition of Done (DoD) Quality Gate
A task is considered "Done" only when the following criteria are met:
*   **Functional:** All unit tests pass with 0 failures.
*   **Static Analysis:** `mypy --strict` returns 0 errors; `ruff` reports 0 violations.
*   **Documentation:** All public-facing classes and methods have Google-style docstrings.
*   **Performance:** Latency benchmarks show no regression (delta < 0.5ms) compared to the `main` branch baseline.
*   **Code Review:** The implementation adheres to the `ARCHITECTURE.md` patterns (specifically the `AsyncRegistry` and `SpeculativeExecutor` patterns).
*   **Cleanup:** All temporary debug logs and print statements have been removed.