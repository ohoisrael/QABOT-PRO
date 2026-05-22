"""QABot Pro — main FastAPI application."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.routes import router
from app.core.config import settings
from app.core.rate_limit import limiter

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="QABot Pro",
    description="AI-powered QA engineer that generates tests, runs them, and analyzes bugs.",
    version="0.1.0",
)

# Wire up the rate limiter — returns 429 with friendly message when exceeded
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS — allow any frontend to talk to it during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


# ============================================================
# Minimal HTML dashboard — Python only, no Next.js needed
# ============================================================

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>QABot Pro — Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root {
  --bg: #0f0f1a;
  --card: #1a1a2e;
  --border: #2a2a45;
  --text: #ddddf0;
  --muted: #8888aa;
  --accent: #6c63ff;
  --accent-2: #4facfe;
  --green: #4ade80;
  --red: #f87171;
  --yellow: #fbbf24;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: -apple-system, 'Segoe UI', sans-serif;
  background: var(--bg);
  color: var(--text);
  padding: 32px;
  min-height: 100vh;
}
.container { max-width: 1100px; margin: 0 auto; }
header {
  display: flex; align-items: center; gap: 12px; margin-bottom: 28px;
}
.logo {
  width: 44px; height: 44px; border-radius: 10px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 14px;
}
h1 { font-size: 22px; font-weight: 600; }
.subtitle { color: var(--muted); font-size: 13px; margin-top: 2px; }
.card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 24px; margin-bottom: 20px;
}
.card h2 {
  font-size: 15px; font-weight: 600; margin-bottom: 14px;
  text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted);
}
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }
label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 6px; }
input, select, textarea {
  width: 100%; padding: 10px 12px; background: var(--bg);
  border: 1px solid var(--border); border-radius: 8px;
  color: var(--text); font-family: inherit; font-size: 13px;
}
textarea { resize: vertical; min-height: 70px; font-family: 'SF Mono', Consolas, monospace; }
input:focus, textarea:focus, select:focus { outline: none; border-color: var(--accent); }
button {
  padding: 11px 22px; background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #fff; border: none; border-radius: 8px;
  font-weight: 600; font-size: 13px; cursor: pointer;
  transition: transform 0.1s;
}
button:hover { transform: translateY(-1px); }
button:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-secondary { background: var(--border); }
.output {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 8px; padding: 14px; font-family: 'SF Mono', Consolas, monospace;
  font-size: 12px; max-height: 400px; overflow: auto; white-space: pre-wrap;
  word-break: break-word;
}
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.stat {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 10px; padding: 14px;
}
.stat-label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
.stat-value { font-size: 22px; font-weight: 700; margin-top: 4px; }
.stat-value.green { color: var(--green); }
.stat-value.red { color: var(--red); }
.spinner {
  display: inline-block; width: 12px; height: 12px;
  border: 2px solid var(--border); border-top-color: var(--accent);
  border-radius: 50%; animation: spin 0.6s linear infinite;
  vertical-align: middle; margin-right: 6px;
}
@keyframes spin { to { transform: rotate(360deg); } }
.test-row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 12px; background: var(--bg); border: 1px solid var(--border);
  border-radius: 8px; margin-bottom: 6px;
}
.badge { font-size: 11px; padding: 3px 9px; border-radius: 20px; font-weight: 600; }
.badge.pass { background: rgba(74,222,128,0.15); color: var(--green); }
.badge.fail { background: rgba(248,113,113,0.15); color: var(--red); }
.badge.error { background: rgba(251,191,36,0.15); color: var(--yellow); }
.bug {
  border: 1px solid var(--border); border-radius: 10px;
  padding: 14px; margin-bottom: 10px; background: var(--bg);
}
.bug-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.sev-critical { background: rgba(248,113,113,0.15); color: var(--red); }
.sev-high { background: rgba(251,191,36,0.15); color: var(--yellow); }
.sev-medium { background: rgba(96,165,250,0.15); color: #60a5fa; }
.sev-low { background: rgba(136,136,170,0.15); color: var(--muted); }
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="logo">QB</div>
    <div>
      <h1>QABot Pro</h1>
      <div class="subtitle">AI-powered QA agent · Gemini + LangChain + FastAPI</div>
    </div>
  </header>

  <!-- Step 1: Generate -->
  <div class="card">
    <h2>1. Generate Test Cases</h2>
    <div class="grid">
      <div>
        <label>Endpoint Path</label>
        <input id="endpoint" value="/api/users" />
      </div>
      <div>
        <label>HTTP Method</label>
        <select id="method">
          <option>GET</option><option selected>POST</option>
          <option>PUT</option><option>PATCH</option><option>DELETE</option>
        </select>
      </div>
    </div>
    <label>Description</label>
    <textarea id="description">Create a new user account. Requires name and email. Returns 201 with user object.</textarea>
    <br><br>
    <button onclick="generateTests()">✨ Generate Tests</button>
    <div id="genOut" class="output" style="margin-top:14px; display:none;"></div>
  </div>

  <!-- Step 2: Run -->
  <div class="card">
    <h2>2. Run Tests Against API</h2>
    <div class="grid">
      <div>
        <label>Base URL</label>
        <input id="baseUrl" value="https://jsonplaceholder.typicode.com" />
      </div>
      <div>
        <label>Auth Token (optional)</label>
        <input id="authToken" placeholder="Bearer token..." />
      </div>
    </div>
    <button onclick="runTests()">▶ Run Tests</button>
    <div id="runOut" style="margin-top:14px; display:none;"></div>
  </div>

  <!-- Step 3: Analyze -->
  <div class="card">
    <h2>3. AI Bug Analysis</h2>
    <button onclick="analyzeBugs()">🔍 Analyze Failures</button>
    <div id="bugOut" style="margin-top:14px; display:none;"></div>
  </div>
</div>

<script>
let lastTests = [];
let lastResults = [];

async function generateTests() {
  const btn = event.target;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Generating...';
  const out = document.getElementById('genOut');
  out.style.display = 'block';
  out.textContent = 'Asking Gemini for test cases...';

  try {
    const res = await fetch('/api/v1/tests/generate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        endpoint: document.getElementById('endpoint').value,
        method: document.getElementById('method').value,
        description: document.getElementById('description').value,
        auth_required: false,
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed');
    lastTests = data.test_cases;
    out.textContent = `Generated ${data.total} test cases:\n\n` + JSON.stringify(data.test_cases, null, 2);
  } catch (e) {
    out.textContent = '❌ ' + e.message;
  } finally {
    btn.disabled = false;
    btn.innerHTML = '✨ Generate Tests';
  }
}

async function runTests() {
  if (!lastTests.length) { alert('Generate tests first!'); return; }
  const btn = event.target;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Running...';
  const out = document.getElementById('runOut');
  out.style.display = 'block';
  out.innerHTML = '<div class="output">Running tests against target...</div>';

  try {
    const res = await fetch('/api/v1/tests/run', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        base_url: document.getElementById('baseUrl').value,
        test_cases: lastTests,
        auth_token: document.getElementById('authToken').value || null,
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed');
    lastResults = data.results;
    out.innerHTML = renderResults(data);
  } catch (e) {
    out.innerHTML = '<div class="output">❌ ' + e.message + '</div>';
  } finally {
    btn.disabled = false;
    btn.innerHTML = '▶ Run Tests';
  }
}

function renderResults(data) {
  let html = '<div class="stats">';
  html += statBox('Total', data.total, '');
  html += statBox('Passed', data.passed, 'green');
  html += statBox('Failed', data.failed, 'red');
  html += statBox('Coverage', data.coverage_pct + '%', '');
  html += '</div><br>';
  for (const r of data.results) {
    const badge = r.status === 'pass' ? 'pass' : r.status === 'fail' ? 'fail' : 'error';
    html += `<div class="test-row">
      <div><span class="badge ${badge}">${r.status.toUpperCase()}</span>
      <span style="margin-left:10px">${r.title}</span></div>
      <div style="color:var(--muted);font-size:12px">${r.actual_status || '—'} / ${r.response_time_ms || 0}ms</div>
    </div>`;
  }
  return html;
}

function statBox(label, value, cls) {
  return `<div class="stat"><div class="stat-label">${label}</div><div class="stat-value ${cls}">${value}</div></div>`;
}

async function analyzeBugs() {
  if (!lastResults.length) { alert('Run tests first!'); return; }
  const btn = event.target;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Analyzing...';
  const out = document.getElementById('bugOut');
  out.style.display = 'block';
  out.innerHTML = '<div class="output">AI is analyzing failures...</div>';

  try {
    const res = await fetch('/api/v1/bugs/analyze', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({results: lastResults})
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed');
    out.innerHTML = renderBugs(data);
  } catch (e) {
    out.innerHTML = '<div class="output">❌ ' + e.message + '</div>';
  } finally {
    btn.disabled = false;
    btn.innerHTML = '🔍 Analyze Failures';
  }
}

function renderBugs(data) {
  let html = `<div class="output" style="margin-bottom:14px">${data.summary}</div>`;
  if (!data.bugs.length) return html + '<div class="output">No bugs! 🎉</div>';
  for (const b of data.bugs) {
    html += `<div class="bug">
      <div class="bug-header">
        <strong>${b.id} — ${b.title}</strong>
        <span class="badge sev-${b.severity}">${b.severity.toUpperCase()}</span>
      </div>
      <div style="font-size:12px;color:var(--muted);margin-bottom:6px">Endpoint: ${b.affected_endpoint}</div>
      <div style="font-size:13px;margin-bottom:8px"><strong>Root cause:</strong> ${b.root_cause}</div>
      <div style="font-size:13px"><strong>Fix:</strong> ${b.suggested_fix}</div>
    </div>`;
  }
  return html;
}
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def dashboard() -> str:
    """Serve the dashboard UI."""
    return DASHBOARD_HTML


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("🤖 %s starting up", settings.app_name)
    if not settings.google_api_key:
        logger.warning("⚠️  GOOGLE_API_KEY not set — AI features will fail!")
    else:
        logger.info("✓ Gemini API key loaded")
