# QABot Pro 🤖

AI-powered QA engineer that **generates test cases**, **runs them against your API**, and **analyzes bugs** — all from a single dashboard.

Built with **Python + FastAPI + LangChain + Gemini Flash** (free tier).

---

## ✨ What it does

1. **Generate** — Describe an API endpoint, get 6-10 AI-generated test cases (happy path, edge cases, security, validation)
2. **Run** — Execute those tests against any HTTP API
3. **Analyze** — Failed tests get fed back to the AI, which produces a structured bug report with severity and suggested fixes

All exposed via a clean web dashboard at `http://localhost:8000`.

---

## 🚀 Quick Start

### 1. Get a free Gemini API key
Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey) → "Create API Key" — no credit card needed.

### 2. Install
```bash
git clone <your-repo> qabot-pro
cd qabot-pro
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env
# Edit .env and paste your Gemini key
```

### 4. Run
```bash
uvicorn app.main:app --reload
```

Open **http://localhost:8000** in your browser. Done.

---

## 🏗️ Project structure

```
qabot-pro/
├── app/
│   ├── main.py              # FastAPI app + dashboard HTML
│   ├── core/
│   │   ├── config.py        # Settings from .env
│   │   ├── llm.py           # Gemini wrapper (LangChain)
│   │   └── models.py        # Pydantic data contracts
│   ├── agents/
│   │   ├── test_generator.py  # AI test case generator
│   │   └── bug_analyzer.py    # AI bug analyzer
│   ├── tools/
│   │   └── test_runner.py     # Pure HTTP test executor
│   └── api/
│       └── routes.py          # REST endpoints
├── tests/
├── requirements.txt
└── .env.example
```

---

## 🛠️ API Reference

### `POST /api/v1/tests/generate`
Generate AI test cases for an endpoint.
```json
{
  "endpoint": "/api/users",
  "method": "POST",
  "description": "Create a new user",
  "auth_required": false
}
```

### `POST /api/v1/tests/run`
Execute a batch of test cases.
```json
{
  "base_url": "https://api.example.com",
  "test_cases": [...],
  "auth_token": "optional-bearer-token"
}
```

### `POST /api/v1/bugs/analyze`
Analyze failed test results with AI.
```json
{
  "results": [...]
}
```

### `GET /api/v1/health`
Health check.

---

## 🧪 Try it locally

Generate tests for the free JSONPlaceholder API:

1. Open `http://localhost:8000`
2. **Step 1** — Endpoint: `/posts`, Method: `POST`, Description: "Create a blog post"
3. Click **Generate Tests** — you'll see 6-10 AI test cases
4. **Step 2** — Base URL: `https://jsonplaceholder.typicode.com`, click **Run**
5. **Step 3** — Click **Analyze Failures** for the AI bug report

---

## 🔐 Notes

- The Gemini free tier gives you generous quota — plenty for testing
- Tests run sequentially to avoid hammering target APIs
- No data is stored; everything is in-memory per request
- CORS is open by default — lock it down before deploying

---

## 📜 License

MIT
