# ManuGraphRAG

Manufacturing Process Graph RAG Prototype

ManuGraphRAG is a Vue 3 + Flask prototype for manufacturing process knowledge management. It combines domain knowledge graphs, retrieval-augmented question answering, process recommendation, graph visualization, entity extraction, and user authentication for rail manufacturing and nuclear-material process scenarios.

The project also keeps privacy and security concerns explicit: runtime secrets are loaded from environment variables, CORS is restricted by configuration, user APIs are JWT-protected, and the public package is scrubbed of local `.env` files, dependency caches, and generated build artifacts.

## Features

- Dual-domain knowledge bases: rail manufacturing and nuclear-material processing
- Knowledge-grounded QA with Qwen / DashScope compatible chat API
- Process recommendation based on graph triples and LLM-enhanced summaries
- Knowledge graph visualization, node search, subgraph expansion, and graph statistics
- Entity and relation extraction for process documents
- JWT-based login, registration, and user profile APIs
- Security-aware public packaging: no hard-coded API keys, configurable CORS origins, and no local runtime secrets in the repository

## Tech Stack

- Backend: Flask, Flask-CORS, PyJWT, Requests, python-dotenv
- Frontend: Vue 3, Vite, Element Plus, TailwindCSS, ECharts, Pinia, Axios
- Data: JSON triples for rail and nuclear-material knowledge bases

## Project Structure

```text
ManuGraphRAG/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── data/
│   │   ├── rail_knowledge.json
│   │   ├── nuclear_knowledge.json
│   │   ├── nuclear_images.json
│   │   └── users.json
│   └── services/
│       ├── knowledge_graph.py
│       ├── qwen_service.py
│       └── user_service.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── pipeline_equal_width.png
```

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Configure `backend/.env`:

```env
DASHSCOPE_API_KEY=your_dashscope_api_key_here
QWEN_MODEL=qwen-turbo
SECRET_KEY=replace-with-your-secret
CORS_ORIGINS=http://localhost:3001
```

The backend runs on `http://localhost:5002` by default.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:3001` by default.

## Main APIs

- `POST /api/chat`: knowledge-grounded QA
- `POST /api/chat/stream`: streaming QA
- `POST /api/recommend`: process recommendation
- `GET /api/recommend/related`: related process lookup
- `POST /api/kg/graph`: graph/subgraph data
- `GET /api/kg/search`: node search
- `GET /api/kg/statistics`: graph statistics
- `POST /api/extract`: entity extraction
- `POST /api/extract/relations`: relation extraction

## Privacy and Security Notes

- API keys and Flask secrets must be provided through `.env`; do not commit runtime secrets.
- CORS defaults to the local frontend origin and can be configured through `CORS_ORIGINS`.
- Protected APIs use JWT authentication; user profile responses avoid returning password hashes.
- The public repository excludes local `.env`, `node_modules`, `dist`, Python caches, and compressed local artifacts.
- For production use, replace demo users, rotate `SECRET_KEY`, configure HTTPS, and use a stronger password-hashing scheme such as bcrypt or Argon2.

## Notes

This repository is prepared as a public prototype package. Runtime secrets, local caches, build artifacts, and dependency folders are intentionally excluded.
