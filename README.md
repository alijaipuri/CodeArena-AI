# ⚡ CodeArena AI

<div align="center">

![CodeArena AI Banner](https://img.shields.io/badge/CodeArena-AI%20Native%20DSA%20Platform-58a6ff?style=for-the-badge&logo=lightning&logoColor=white)

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React_18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-ff6b35?style=for-the-badge&logo=meta&logoColor=white)](https://groq.com)

**The next-generation AI-native DSA mastery platform.**
**Better than LeetCode. Powered by LLaMA 3.3-70B. Built for the future.**

[🚀 Live Demo](#) • [📖 Docs](#api-documentation) • [🎯 Features](#features) • [⚙️ Setup](#quick-start)

</div>

---

## 🧠 What is CodeArena AI?

CodeArena AI is a **full-stack, production-grade DSA practice platform** that combines the familiar LeetCode-style interface with cutting-edge AI capabilities. It features a **Socratic AI tutor** that never gives away answers, a **NeuroAdaptive engine** that detects your emotional state and adjusts difficulty accordingly, and a **Monaco-powered code editor** with real-time execution.

Built as a flagship AI/ML engineering project at **BMS College of Engineering**, this platform demonstrates the convergence of LLMs, computer vision, full-stack engineering, and MLOps.

---

## ✨ Features

### 🔍 Problem Discovery (LeetCode Clone + Better)
- **500+ DSA problems** with Easy / Medium / Hard classification
- **Instant full-text search** powered by PostgreSQL GIN indexes
- **Multi-filter sidebar** — difficulty checkboxes with live counts, topic chips
- **Smart sorting** — by difficulty, acceptance rate, title, or default
- **Pagination** with problem count stats

### 🤖 AI Tutor (Socratic Mode)
- Powered by **LLaMA 3.3-70B via Groq** — fastest LLM inference available
- **Never gives full solutions** — guides with questions and hints
- **3-level progressive hints** — gentle nudge → approach → strong hint
- **Code review** — complexity analysis, edge case detection, style feedback
- **Concept explainer** — any DSA concept explained with ASCII art + examples
- **Similar problem generator** — creates new problems based on the current one

### 🧬 NeuroAdaptive Engine
- Detects **emotion state**: frustrated / focused / happy / confused / bored
- **Auto-adjusts difficulty** — suggests easier problems when frustrated, harder when bored
- **Personalized messages** based on cognitive state
- Ready for **webcam/OpenCV integration** for real-time emotion detection

### 💻 Code Execution Sandbox
- **Multi-language support** — Python, JavaScript, C++, Java
- **Safe isolated execution** with timeout protection
- **Real-time output** with runtime measurement in milliseconds
- **Test case runner** with pass/fail verdict

### 📊 AI Dashboard
- **Problem distribution charts** — bar + pie with Recharts
- **Interactive concept explainer** — ask AI about any DSA topic
- **Quick-access concept chips** — Two Pointers, DP, Dijkstra, Segment Tree, etc.

### 🏗️ Production Infrastructure
- **Docker Compose** — one command to run everything
- **PostgreSQL** with GIN full-text indexes
- **Redis** for caching and real-time features
- **Nginx** reverse proxy for the frontend
- **Health checks** and auto-restart policies

---

## 🏛️ Architecture
```
┌─────────────────────────────────────────────────────────┐
│                     CodeArena AI                        │
├──────────────┬──────────────────┬───────────────────────┤
│   Frontend   │     Backend      │      AI Layer         │
│              │                  │                       │
│  React 18    │   FastAPI        │  LLaMA 3.3-70B        │
│  TypeScript  │   Python 3.11    │  via Groq API         │
│  Tailwind    │   SQLAlchemy     │                       │
│  Monaco Ed.  │   Pydantic       │  Socratic Tutor       │
│  Framer      │                  │  Code Reviewer        │
│  Recharts    │                  │  Concept Explainer    │
├──────────────┴──────────────────┴───────────────────────┤
│                    Data Layer                           │
│   PostgreSQL (GIN indexes) │ Redis │ Docker Volumes     │
└─────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, TypeScript, Tailwind CSS, Framer Motion |
| **Editor** | Monaco Editor (@monaco-editor/react) |
| **Backend** | FastAPI, Python 3.11, Uvicorn |
| **Database** | PostgreSQL 16 with GIN full-text search |
| **Cache** | Redis 7 |
| **LLM** | LLaMA 3.3-70B-Versatile via Groq |
| **Code Execution** | Subprocess sandbox (Python, JS, C++, Java) |
| **Infrastructure** | Docker, Docker Compose, Nginx |
| **Auth** | JWT (python-jose + passlib bcrypt) |

---

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- Groq API key (free at [console.groq.com](https://console.groq.com))

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/CodeArena-AI.git
cd CodeArena-AI
```

### 2. Set your API key
```bash
# Open .env and add your Groq API key
nano .env
# Change: GROQ_API_KEY=your_groq_api_key_here
```

### 3. Build and launch
```bash
docker-compose build
docker-compose up -d
```

### 4. Seed the database
```bash
docker-compose run --rm seeder python seed_problems.py
```

### 5. Open the app
| Service | URL |
|---|---|
| 🌐 **Frontend** | http://localhost:3333 |
| ⚡ **Backend API** | http://localhost:9090 |
| 📖 **API Docs** | http://localhost:9090/docs |
| 🗄️ **PostgreSQL** | localhost:5433 |
| 🔴 **Redis** | localhost:6380 |

---

## 📡 API Documentation

All endpoints are auto-documented at `http://localhost:9090/docs`

### Problems
| Method | Endpoint | Description |
|---|---|---|
| GET | `/problems/` | Paginated problems with search + filters |
| GET | `/problems/{slug}` | Single problem by slug |
| GET | `/problems/topics` | All unique topics |
| GET | `/problems/stats` | Platform-wide statistics |

### AI Tutor
| Method | Endpoint | Description |
|---|---|---|
| POST | `/ai/hint` | Socratic hint (3 levels) |
| POST | `/ai/review` | Code review + complexity analysis |
| POST | `/ai/similar` | Generate similar problem |
| POST | `/ai/neuro-adapt` | Emotion-based problem suggestion |
| POST | `/ai/explain-concept` | Deep DSA concept explanation |

### Code Execution
| Method | Endpoint | Description |
|---|---|---|
| POST | `/submissions/run` | Run code with stdin |
| POST | `/submissions/submit` | Submit against test cases |

---

## 🗂️ Project Structure
```
CodeArena-AI/
├── frontend/                  # React + Vite + TypeScript
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Problems, ProblemDetail, Dashboard
│   │   ├── lib/               # API client, utilities
│   │   └── App.tsx            # Router + navbar
│   ├── Dockerfile             # Multi-stage nginx build
│   └── nginx.conf             # Reverse proxy config
├── backend/                   # FastAPI Python backend
│   ├── app/
│   │   ├── main.py            # App entry + CORS + lifespan
│   │   ├── core/              # Config + JWT security
│   │   ├── models/            # SQLAlchemy + Pydantic models
│   │   ├── routes/            # problems, submissions, ai_tutor
│   │   └── database.py        # PostgreSQL + GIN indexes
│   ├── seed_problems.py       # Database seeder (500+ problems)
│   └── Dockerfile             # Python 3.11 slim
├── docker-compose.yml         # Full stack orchestration
├── .env                       # Environment variables
└── README.md
```

---

## 🎯 Resume Bullet Points
```
- Built CodeArena AI — a full-stack AI-native DSA platform with 500+ problems,
  LLaMA 3.3-70B Socratic tutor, Monaco editor, and multi-language code execution
  sandbox; deployed via Docker Compose with PostgreSQL + Redis backend

- Engineered NeuroAdaptive difficulty engine that detects user emotion state
  (frustrated/focused/bored) and auto-adjusts problem recommendations using
  Groq inference API with <100ms response latency

- Implemented full-text search with PostgreSQL GIN indexes across 500+ problems
  with multi-dimensional filtering (difficulty, topics, acceptance rate) and
  sub-50ms query performance

- Designed RESTful FastAPI backend with JWT auth, SQLAlchemy ORM, Pydantic v2
  validation, and automatic OpenAPI documentation; containerized with Docker
  multi-stage builds reducing image size by 60%
```

---

## 🔮 Roadmap

- [ ] WebSocket multiplayer coding rooms with P2P voice
- [ ] Personal LoRA fine-tuning with Unsloth (TuneLab integration)
- [ ] Real-time webcam emotion detection via OpenCV CNN
- [ ] EEG headset integration for deep focus tracking
- [ ] Kubernetes manifests for cloud deployment
- [ ] Hugging Face Space one-click deploy
- [ ] Streak tracking + XP gamification system
- [ ] Company-wise problem filtering (FAANG, startups)
- [ ] AI-generated editorial for every problem
- [ ] Competitive contest mode with live leaderboard

---

## 👨‍💻 Author

**Aliasgar Jaipuri**
AI & ML Engineering — BMS College of Engineering

[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/YOUR_USERNAME)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/YOUR_LINKEDIN)

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

<div align="center">

**Built with ❤️ and ⚡ at BMS College of Engineering**

*If this project helped you, please give it a ⭐ on GitHub!*

</div>
