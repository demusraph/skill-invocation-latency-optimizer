import asyncio
import json
import sqlite3
import time
import uuid
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

# --- Data Models ---

@dataclass
class LatencyMetric:
    id: str
    skill_name: str
    latency_ms: float
    timestamp: float

class SkillInput(BaseModel):
    skill_name: str
    latency_ms: float

# --- Database Layer ---

class Database:
    def __init__(self, db_path: str = "latency_optimizer.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id TEXT PRIMARY KEY,
                    skill_name TEXT,
                    latency_ms REAL,
                    timestamp REAL
                )
            """)

    def add_metric(self, metric: LatencyMetric):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO metrics VALUES (?, ?, ?, ?)",
                (metric.id, metric.skill_name, metric.latency_ms, metric.timestamp)
            )

    def get_all_metrics(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 50")
            return [dict(row) for row in cursor.fetchall()]

# --- Application Setup ---

app = FastAPI(title="Skill Invocation Latency Optimizer")
db = Database()

# --- Web UI Template ---

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Latency Optimizer</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = { darkMode: 'class', theme: { extend: { colors: { bg: '#09090B', card: '#121214', border: '#27272A' } } } }
    </script>
</head>
<body class="bg-[#09090B] text-gray-300 font-sans antialiased p-8">
    <div class="max-w-4xl mx-auto">
        <header class="mb-10">
            <h1 class="text-2xl font-bold text-white tracking-tight">Latency Optimizer</h1>
            <p class="text-sm text-gray-500">Real-time skill invocation performance telemetry.</p>
        </header>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
            <div class="bg-[#121214] border border-[#27272A] p-6 rounded-lg">
                <label class="block text-xs uppercase tracking-widest text-gray-500 mb-2">Skill Name</label>
                <input id="skillName" type="text" class="w-full bg-transparent border-b border-[#27272A] focus:border-white outline-none py-2 text-white" placeholder="e.g. vector_search">
            </div>
            <div class="bg-[#121214] border border-[#27272A] p-6 rounded-lg">
                <label class="block text-xs uppercase tracking-widest text-gray-500 mb-2">Latency (ms)</label>
                <input id="latencyMs" type="number" class="w-full bg-transparent border-b border-[#27272A] focus:border-white outline-none py-2 text-white" placeholder="0.0">
            </div>
            <div class="flex items-end">
                <button onclick="submitMetric()" class="w-full bg-white text-black font-medium py-3 rounded hover:bg-gray-200 transition-colors">Record Metric</button>
            </div>
        </div>

        <div class="bg-[#121214] border border-[#27272A] rounded-lg overflow-hidden">
            <table class="w-full text-left text-sm">
                <thead class="bg-[#18181B] text-gray-400 uppercase text-xs">
                    <tr>
                        <th class="px-6 py-4">Skill</th>
                        <th class="px-6 py-4">Latency</th>
                        <th class="px-6 py-4">Timestamp</th>
                    </tr>
                </thead>
                <tbody id="metricsTable" class="divide-y divide-[#27272A]"></tbody>
            </table>
        </div>
    </div>

    <script>
        async function fetchMetrics() {
            const res = await fetch('/api/metrics');
            const data = await res.json();
            const tbody = document.getElementById('metricsTable');
            tbody.innerHTML = data.map(m => `
                <tr class="hover:bg-[#18181B] transition-colors">
                    <td class="px-6 py-4 font-mono text-white">${m.skill_name}</td>
                    <td class="px-6 py-4 font-mono">${m.latency_ms.toFixed(2)}ms</td>
                    <td class="px-6 py-4 text-gray-500">${new Date(m.timestamp * 1000).toLocaleTimeString()}</td>
                </tr>
            `).join('');
        }

        async function submitMetric() {
            const skill_name = document.getElementById('skillName').value;
            const latency_ms = parseFloat(document.getElementById('latencyMs').value);
            await fetch('/api/metrics', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ skill_name, latency_ms })
            });
            fetchMetrics();
        }
        setInterval(fetchMetrics, 5000);
        fetchMetrics();
    </script>
</body>
</html>
"""

# --- API Routes ---

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    return HTML_TEMPLATE

@app.get("/api/metrics")
async def get_metrics():
    return db.get_all_metrics()

@app.post("/api/metrics")
async def post_metric(input: SkillInput):
    metric = LatencyMetric(
        id=str(uuid.uuid4()),
        skill_name=input.skill_name,
        latency_ms=input.latency_ms,
        timestamp=time.time()
    )
    db.add_metric(metric)
    return {"status": "success"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)