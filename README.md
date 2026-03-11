# 📊 Sales Insight Automator

> Upload a sales dataset → AI generates an executive summary → delivered straight to your inbox.

[![CI](https://github.com/<owner>/sales-insight-automator/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/sales-insight-automator/actions/workflows/ci.yml)

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    subgraph Client
        A[React SPA<br/>Vite + Nginx]
    end

    subgraph Server
        B[FastAPI Backend]
        C[Pandas Engine]
        D[AI Summarizer]
        E[Email Service]
    end

    subgraph External
        F[Google Gemini API]
        G[SMTP / Gmail]
    end

    A -- "POST /upload<br/>multipart/form-data" --> B
    B --> C -- stats --> D
    D -- prompt --> F
    F -- summary --> D
    D --> E
    E -- email --> G
    B -- JSON response --> A
```

---

## ✨ Features

| Feature | Details |
|---------|---------|
| **File Upload** | Drag-and-drop CSV / XLSX with validation |
| **AI Summary** | Google Gemini generates executive-level insights |
| **Email Delivery** | HTML-formatted summary sent via SMTP |
| **Security** | File type/size validation, rate limiting, env-based secrets |
| **Containerised** | One-command launch with `docker compose` |
| **CI/CD** | GitHub Actions lint + build on every PR |

---

## 📁 Project Structure

```
sales-insight-automator/
├── backend/
│   ├── main.py              # FastAPI app & /upload endpoint
│   ├── summarizer.py        # Gemini AI integration
│   ├── email_service.py     # SMTP email sender
│   ├── requirements.txt     # Python dependencies
│   └── Dockerfile           # Production backend image
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # React upload SPA
│   │   ├── index.css        # Global styles
│   │   └── main.jsx         # React entry point
│   ├── index.html           # HTML shell
│   ├── vite.config.js       # Vite configuration
│   ├── nginx.conf           # Nginx reverse-proxy config
│   ├── package.json         # Node dependencies
│   └── Dockerfile           # Production frontend image
├── .github/workflows/
│   └── ci.yml               # GitHub Actions CI pipeline
├── docker-compose.yml       # Orchestration
├── .env.example             # Environment variable template
├── .gitignore
├── sample_sales_data.csv    # Test dataset
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- A **Google Gemini API key** → [Get one here](https://aistudio.google.com/app/apikey)
- A **Gmail App Password** (or other SMTP credentials)

### 1. Clone & configure

```bash
git clone https://github.com/<owner>/sales-insight-automator.git
cd sales-insight-automator

cp .env.example .env
# Edit .env and fill in your keys
```

### 2. Launch with Docker Compose

```bash
docker compose up --build
```

| Service  | URL |
|----------|-----|
| Frontend | <http://localhost:3000> |
| Backend API | <http://localhost:8000> |
| Swagger Docs | <http://localhost:8000/docs> |

### 3. Try it out

Upload the included `sample_sales_data.csv`, enter your email, and click **Generate & Send Summary**.

---

## 🔧 Local Development (without Docker)

<details>
<summary>Backend</summary>

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

</details>

<details>
<summary>Frontend</summary>

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/upload` requests to `http://localhost:8000`.

</details>

---

## 🔐 Security

| Protection | Implementation |
|------------|----------------|
| File type validation | Only `.csv` and `.xlsx` accepted |
| File size limit | 10 MB maximum |
| Rate limiting | 10 requests / minute per IP (`slowapi`) |
| Secrets management | All credentials in `.env`, never committed |
| Input validation | FastAPI + Pydantic schemas |
| Non-root container | Backend runs as `appuser` inside Docker |

---

## 🌍 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | `AIza...` |
| `EMAIL_USER` | SMTP sender address | `you@gmail.com` |
| `EMAIL_PASS` | SMTP password / app password | `abcd efgh ijkl mnop` |
| `SMTP_SERVER` | SMTP host | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port | `587` |

---

## 📡 API Documentation

FastAPI auto-generates interactive docs:

- **Swagger UI** → <http://localhost:8000/docs>
- **ReDoc** → <http://localhost:8000/redoc>

### Example `curl` request

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@sample_sales_data.csv" \
  -F "email=recipient@example.com"
```

### Example response

```json
{
  "status": "success",
  "message": "Executive summary sent to recipient@example.com",
  "statistics": {
    "total_revenue": 1659269.45,
    "total_units_sold": 6905,
    "best_performing_region": "West",
    "best_product_category": "Electronics"
  },
  "summary": "## Executive Summary\n\n..."
}
```

---

## 🚢 Deployment

### Frontend → Vercel

1. Push the repository to GitHub.
2. Import the project in [Vercel](https://vercel.com).
3. Set **Root Directory** to `frontend`.
4. Set the **Build Command** to `npm run build` and **Output Directory** to `dist`.
5. Add environment variable `VITE_API_URL` pointing to your deployed backend URL.

### Backend → Render

1. Create a new **Web Service** on [Render](https://render.com).
2. Set **Root Directory** to `backend`.
3. Set **Build Command**: `pip install -r requirements.txt`
4. Set **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add all environment variables from `.env.example`.

---

## 🔄 CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every **pull request to `main`**:

1. ✅ Install & lint backend (flake8)
2. ✅ Verify backend imports
3. ✅ Install & build frontend
4. ✅ Validate Docker Compose config

---

## 📸 Screenshots

> *Replace the placeholders below with actual screenshots of your running application.*

| Upload Screen | Success Screen |
|:---:|:---:|
| *(screenshot placeholder)* | *(screenshot placeholder)* |

| Swagger Docs | Email Result |
|:---:|:---:|
| *(screenshot placeholder)* | *(screenshot placeholder)* |

---

## 📄 License

This project is provided as-is for educational and prototyping purposes.
