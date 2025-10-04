# Quant Graph Starter (Local Practice Kit)

A minimal, practical scaffold to practice building a DAG-based quant infra:
- **Graph & Nodes**: abstract Node interface, DAG with dirty-propagation
- **Async orchestration**: `asyncio` for I/O, `ProcessPoolExecutor` for CPU tasks
- **State**: pluggable store (in-memory or Redis). Redis via `docker-compose`
- **Reconciliation & Publish**: primary/secondary compare and publish to Redis
- **Monitor**: simple Streamlit app visualizing node states and dependencies

## Quickstart

### 0) Python env
```bash
python -m venv .venv
source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
```

### 1) Start Redis
```bash
docker compose up -d
```

### 2) Run the sample graph
Terminal A:
```bash
python -m sample.run_local  # simulates market ticks + incremental recompute
```

### 3) Open the monitor
Terminal B:
```bash
streamlit run streamlit_app.py
```
Open the URL Streamlit shows (usually http://localhost:8501).

### 4) What to look for
- Market ticks update `MarketDataNode` → downstream nodes get **dirty** → recompute
- Reconciliation compares primary vs secondary signal
- Publisher writes final values and a mini risk report to Redis
- Streamlit shows node values, versions, and edges

### 5) Tests
```bash
pytest -q
```

## Project layout
```
graphkit/
  dag.py         # DAG + dirty-propagation
  executor.py    # asyncio orchestrator + process pool for CPU compute
  nodes.py       # Node ABC + example base classes
  storage.py     # InMemoryStore / RedisStore
  reconcile.py   # simple reconcile logic
  publish.py     # publisher interfaces
  monitoring.py  # metrics/logging stubs
sample/
  sample_graph.py
  run_local.py
streamlit_app.py  # mini monitor
docker-compose.yml
requirements.txt
tests/
  test_dag.py
```

## Customize
- Add new node types in `graphkit/nodes.py` or as separate modules.
- Extend `reconcile.py` with your rules.
- Replace Streamlit with your preferred GUI, or integrate Prometheus/Grafana.

Enjoy hacking!
