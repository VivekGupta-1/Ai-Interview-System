# 🤖 InterviewAI Pro

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Render](https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=white)

**An AI-powered smart interview simulation platform with NLP scoring, voice input, and real-time analytics.**

[Live Demo](#deployment) · [Features](#features) · [Installation](#installation) · [API](#api-endpoints)

</div>

---

## 📋 Project Overview

**InterviewAI Pro** is a full-stack web application that simulates technical job interviews using Artificial Intelligence. Candidates answer role-specific questions via text or voice, and receive instant scores powered by **TF-IDF Cosine Similarity** (NLP). Admins manage questions, view candidate reports, and track platform analytics through a professional dashboard.

Built as a **minor project** showcasing end-to-end full-stack development: database design, REST APIs, NLP integration, voice AI, responsive UI, and cloud deployment.

---

## ✨ Features

### 👤 Candidate Features
- **Registration & Login** — Secure authentication with hashed passwords
- **Role Selection** — Python Developer, Web Developer, Data Analyst, and more
- **AI Interview** — Question-by-question interview with a 15-minute timer
- **Voice Input** — Web Speech API for hands-free voice answers
- **Text-to-Speech** — Have questions read aloud before answering
- **Instant Results** — Score ring animation, grade, per-question breakdown
- **Interview History** — Dashboard showing all past sessions with scores

### 🛡️ Admin Features
- **Admin Dashboard** — Platform stats, charts, recent interviews
- **Question Bank** — Add, edit, delete interview questions with search & filter
- **Candidate Management** — View all registered users and their performance
- **Reports** — Filter and view all completed interview reports
- **Analytics Charts** — 7-day activity chart, score distribution, popular roles

### 🧠 AI/NLP Engine
- **TF-IDF Vectorization** with bigram support (scikit-learn)
- **Cosine Similarity** scoring against model answers
- **Keyword Coverage** analysis for comprehensive evaluation
- **Pure-Python fallback** if scikit-learn unavailable (no external dependency crash)

### 🎤 Voice AI
- **Web Speech API** — Browser-native, no server cost
- **Real-time transcription** — Interim and final results
- **Text-to-Speech** — Question read-aloud via SpeechSynthesis API
- Input mode tracked (`voice` vs `text`) per answer

---

## 🛠️ Tech Stack

| Layer       | Technology                         |
|-------------|-----------------------------------|
| Backend     | Python 3.11, Flask 3.0            |
| Database    | PostgreSQL (prod), SQLite (dev)   |
| ORM         | SQLAlchemy 2.0 + Flask-SQLAlchemy |
| NLP         | scikit-learn (TF-IDF + Cosine)    |
| Frontend    | Bootstrap 5.3, Vanilla JS         |
| Charts      | Chart.js 4.4                      |
| Voice       | Web Speech API (browser-native)   |
| Auth        | Session-based + Werkzeug hashing  |
| Server      | Gunicorn                          |
| Deployment  | Render (PostgreSQL + Web Service) |

---

## 📁 Folder Structure

```
interview_pro/
├── app/
│   ├── __init__.py              # App factory
│   ├── models/
│   │   └── db.py                # SQLAlchemy models
│   ├── routes/
│   │   ├── auth.py              # Login, register, logout
│   │   ├── candidate.py         # Interview flow + API
│   │   └── admin.py             # Admin CRUD + stats
│   ├── services/
│   │   ├── evaluator.py         # NLP scoring engine
│   │   └── seed.py              # Sample questions + admin
│   ├── static/
│   │   ├── css/style.css        # Custom design system
│   │   └── js/main.js           # Sidebar, voice, utilities
│   └── templates/
│       ├── base.html            # Sidebar layout
│       ├── login.html
│       ├── register.html
│       ├── candidate/
│       │   ├── dashboard.html
│       │   ├── select_role.html
│       │   ├── interview.html   # Voice AI + timer
│       │   └── result.html      # Score ring + charts
│       └── admin/
│           ├── dashboard.html   # Stats + charts
│           ├── questions.html   # CRUD modals
│           ├── users.html
│           ├── reports.html
│           └── report_detail.html
├── wsgi.py                      # Gunicorn entry point
├── gunicorn.conf.py
├── Procfile                     # Render/Heroku
├── render.yaml                  # Render IaC config
├── runtime.txt                  # Python version
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Installation (Local)

### Prerequisites
- Python 3.11+
- Git

### Step 1: Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/interviewai-pro.git
cd interviewai-pro
```

### Step 2: Create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure environment
```bash
cp .env.example .env
# Edit .env with your values (SQLite works out of the box for dev)
```

Your `.env` file:
```env
SECRET_KEY=any-random-string-here
DATABASE_URL=sqlite:///interview.db
```

### Step 5: Run the app
```bash
python wsgi.py
# OR with gunicorn:
gunicorn wsgi:app -c gunicorn.conf.py
```

Open http://localhost:10000

### Default Credentials
| Role      | Email                  | Password  |
|-----------|------------------------|-----------|
| Admin     | admin@interview.com    | admin123  |
| Candidate | Register a new account | —         |

---

## ☁️ Deployment on Render

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: InterviewAI Pro"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/interviewai-pro.git
git push -u origin main
```

### Step 2: Create Render Account
Go to [render.com](https://render.com) and sign up (free tier available).

### Step 3: Create PostgreSQL Database
1. Render Dashboard → **New** → **PostgreSQL**
2. Name: `interviewai-db`
3. Plan: Free
4. Click **Create Database**
5. Copy the **Internal Database URL**

### Step 4: Deploy Web Service
1. Render Dashboard → **New** → **Web Service**
2. Connect your GitHub repo
3. Settings:
   - **Name**: `interviewai-pro`
   - **Runtime**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn wsgi:app -c gunicorn.conf.py`

### Step 5: Environment Variables
In Render web service → **Environment**:

| Key | Value |
|-----|-------|
| `SECRET_KEY` | (click Generate) |
| `DATABASE_URL` | (paste your PostgreSQL Internal URL) |

### Step 6: Deploy
Click **Create Web Service**. Render will build and deploy automatically.

> 💡 **Tip**: Use `render.yaml` for Infrastructure-as-Code deployment by connecting the blueprint in Render dashboard.

### Troubleshooting
| Issue | Fix |
|-------|-----|
| `psycopg2` error | Ensure `psycopg2-binary` is in requirements.txt |
| `postgres://` URL error | Already handled in `__init__.py` (auto-replaced) |
| 500 on first load | Check DATABASE_URL is set correctly in Render env vars |
| scikit-learn memory | Remove it from requirements.txt; pure-Python fallback kicks in |

---

## 🔗 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Redirect to login or dashboard |
| GET/POST | `/login` | Login |
| GET/POST | `/register` | Register |
| GET | `/logout` | Logout |
| GET | `/dashboard` | Candidate dashboard |
| GET | `/select-role` | Choose interview role |
| GET | `/start-interview/<role>` | Start new interview |
| GET/POST | `/interview/question` | Get/submit question |
| GET | `/interview/submit` | Finalize interview |
| GET | `/result/<id>` | View result |
| POST | `/api/evaluate-voice` | AJAX: evaluate voice transcript |
| GET | `/admin/` | Admin dashboard |
| GET/POST | `/admin/questions` | Question CRUD |
| GET | `/admin/users` | Candidate list |
| GET | `/admin/reports` | Reports list |
| GET | `/admin/report/<id>` | Report detail |
| GET | `/admin/api/stats` | JSON: 7-day activity |

---

## 🧠 NLP Evaluation Algorithm

```
Score = (0.7 × TF-IDF Cosine Similarity) + (0.3 × Keyword Coverage)
Final Score = Score × 10  [capped at 10]
```

- **TF-IDF**: Term Frequency-Inverse Document Frequency with bigrams
- **Cosine Similarity**: Angular distance between vectorized answer and model
- **Keyword Coverage**: % of model answer keywords present in candidate answer

---

## 🔮 Future Scope

- [ ] **JWT Authentication** — Stateless token-based auth
- [ ] **Resume Parser** — Auto-select role from uploaded PDF resume
- [ ] **GPT Integration** — OpenAI API for more nuanced scoring
- [ ] **Video Interview** — WebRTC-based video recording
- [ ] **Email Reports** — Send PDF report to candidate email
- [ ] **Leaderboard** — Public ranking by role
- [ ] **Question Import** — CSV bulk upload for questions
- [ ] **Multi-language** — Hindi, Spanish support

---

## 👨‍💻 Author

**[Your Name]**  
Full-Stack Developer | AI/ML Enthusiast

- GitHub: [@your-username](https://github.com/your-username)
- LinkedIn: [your-linkedin](https://linkedin.com/in/your-linkedin)
- Email: your@email.com

---

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
  <strong>⭐ Star this repo if it helped you!</strong><br>
  Made with ❤️ using Flask + Bootstrap + AI
</div>
