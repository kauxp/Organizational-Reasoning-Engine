# Organizational Reasoning Engine

A Q&A system that answers questions about your organization using internal knowledge — commits, issues, Slack threads, and wiki docs — and improves over time through expert corrections.

## Setup

**Backend**

```bash
cd server
python -m venv res-env
source res-env/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill in your API key in .env
uvicorn main:app --port 8000
```

**Frontend**

```bash
cd client
npm install
npm run dev
```

Open http://localhost:5173

## How it works

Ask a question. The engine retrieves relevant documents, reasons through them, and returns an answer (V1). Submit an expert correction and it runs a gap analysis, learns a pattern, then re-reasons with that context to produce an improved answer (V2).

The Analytics page tracks accuracy improvement across learning cycles.
