<div align="center">

```
 ██████╗██╗      ██████╗ ██╗   ██╗██████╗ ██╗      ███████╗███╗   ██╗███████╗
██╔════╝██║     ██╔═══██╗██║   ██║██╔══██╗██║      ██╔════╝████╗  ██║██╔════╝
██║     ██║     ██║   ██║██║   ██║██║  ██║██║      █████╗  ██╔██╗ ██║███████╗
██║     ██║     ██║   ██║██║   ██║██║  ██║██║      ██╔══╝  ██║╚██╗██║╚════██║
╚██████╗███████╗╚██████╔╝╚██████╔╝██████╔╝███████╗ ███████╗██║ ╚████║███████║
 ╚═════╝╚══════╝ ╚═════╝  ╚═════╝ ╚═════╝ ╚══════╝ ╚══════╝╚═╝  ╚═══╝╚══════╝
```

# ☁️ CloudLens — AI Cloud Cost Intelligence

**Stop guessing. Start saving.**
*An AI-powered Azure cost detective that finds waste, flags issues, and gives you the exact commands to fix them.*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactjs.org)
[![OpenAI](https://img.shields.io/badge/GPT--4o-Powered-412991?style=flat-square&logo=openai&logoColor=white)](https://openai.com)
[![Azure](https://img.shields.io/badge/Azure-CLI-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)](https://azure.microsoft.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

[Features](#-features) · [Demo Flow](#-demo-flow) · [Quick Start](#-quick-start) · [Architecture](#-architecture) · [API Docs](#-api-reference)

</div>

---

## 🔍 What is CloudLens?

CloudLens is a full-stack AI application that **automatically audits your Azure Resource Groups for cost waste**. It combines fast rule-based detection with GPT-4o's reasoning to find issues a standard billing dashboard would never surface — then hands you the exact Azure CLI command to fix each one.

> Think of it as a **smart cloud accountant** that runs in seconds, not hours.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **Dual Detection Engine** | Rule-based checks (10 detectors) + GPT-4o AI analysis working together |
| ⚡ **Real-time Progress** | WebSocket-powered live status updates during analysis |
| 🔐 **Secure Auth** | JWT authentication with bcrypt password hashing |
| 📊 **Rich Reports** | Severity breakdown, savings estimates, copy-paste fix commands |
| 📜 **Analysis History** | Full history of all past scans per user |
| 🎨 **Modern UI** | Glassmorphism + neon dark theme inspired by uiverse.io |
| 🛡️ **10 Cost Detectors** | Covers VMs, disks, storage, IPs, NSGs, load balancers & more |

---

## 🕵️ What CloudLens Detects

```
┌─────────────────────────────────────────────────────────────┐
│  DETECTION ENGINE                                           │
├─────────────────────┬───────────┬───────────────────────────┤
│  Detector           │ Severity  │ What it catches           │
├─────────────────────┼───────────┼───────────────────────────┤
│  Oversized VMs      │ 🔴 High   │ 8+ vCPU SKUs              │
│  LB No Backends     │ 🔴 High   │ Idle load balancers       │
│  Permissive NSGs    │ 🔴 High   │ 0.0.0.0/0 on SSH/RDP/DB   │
│  Orphaned Disks     │ 🟡 Medium │ Unattached managed disks  │
│  Unused Static IPs  │ 🟡 Medium │ Reserved but unattached   │
│  Geo-Redundant GRS  │ 🟡 Medium │ Unnecessary GRS/RAGRS     │
│  Unused File Shares │ 🟡 Medium │ 100GB+ quota, 0GB used    │
│  Stale Hot Blobs    │ 🟢 Low    │ Old blobs in Hot tier     │
│  Redundant Storage  │ 🟢 Low    │ 5+ accounts in one RG     │
│  Oversized OS Disks │ 🟢 Low    │ OS disks > 256 GB         │
└─────────────────────┴───────────┴───────────────────────────┘
```

---

## 🚀 Demo Flow

```
1. Sign up / Log in
        ↓
2. Select Azure Resource Group
        ↓
3. Click "Run Analysis"
        ↓
4. Watch live WebSocket progress
   ☁ Fetching resource groups...
   ⬡ Scanning resources...
   ◈ AI cost analysis...
   ⬡ Storing results...
   ✓ Complete!
        ↓
5. View full report with:
   • Severity breakdown chart
   • Per-issue explanations
   • Estimated monthly savings
   • Copy-paste az fix commands
        ↓
6. Browse history anytime
```

---

## 🛠 Tech Stack

```
┌──────────────┬────────────────────────────────────────────┐
│  Layer       │  Technology                                │
├──────────────┼────────────────────────────────────────────┤
│  Frontend    │  React 18 + Vite + TypeScript + Tailwind   │
│  UI Style    │  Glassmorphism · Neon · Orbitron font      │
│  Backend     │  Python FastAPI + asyncio                  │
│  Auth        │  JWT (PyJWT) + bcrypt                      │
│  Cloud Scan  │  Azure CLI (subprocess)                    │
│  AI Engine   │  OpenAI GPT-4o                             │
│  Database    │  Azure PostgreSQL (asyncpg)                │
│  Realtime    │  FastAPI WebSocket                         │
│  Testing     │  pytest (40+ unit tests)                   │
└──────────────┴────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
cloudlens/
│
├── backend/
│   ├── main.py              # FastAPI app — all routes + WebSocket + auth
│   ├── azure_scanner.py     # Azure CLI wrapper — lists RGs and resources
│   ├── ai_analyzer.py       # Two-stage analysis: rules → GPT-4o
│   ├── cost_detector.py     # 10 rule-based cost detectors
│   ├── db.py                # PostgreSQL — users + analyses tables
│   ├── test_cost_detector.py # 40+ unit tests for all detectors
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── tailwind.config.js
    ├── vite.config.ts
    └── src/
        ├── App.tsx           # Router + auth guard
        ├── api.ts            # API calls + WebSocket helper
        ├── index.css         # Global styles + neon/glass classes
        ├── pages/
        │   ├── Login.tsx
        │   ├── Signup.tsx
        │   ├── Dashboard.tsx # RG selector + analysis trigger
        │   ├── Report.tsx    # Full results with severity + fix cmds
        │   └── History.tsx   # Past analyses list
        └── components/
            ├── Navbar.tsx
            └── ProgressTracker.tsx  # Live WebSocket step tracker
```

---

## ⚡ Quick Start

### Prerequisites

- ✅ [Azure CLI](https://aka.ms/installazurecliwindows) installed and logged in (`az login`)
- ✅ Active Azure subscription with resource groups
- ✅ Azure Database for PostgreSQL (Flexible Server)
- ✅ OpenAI API key from [platform.openai.com](https://platform.openai.com/api-keys)
- ✅ Python 3.10+
- ✅ Node.js 18+

### 1 — Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/cloudlens.git
cd cloudlens
```

### 2 — Backend setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:
```env
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://user:password@host.postgres.database.azure.com:5432/postgres?sslmode=require
JWT_SECRET=your-super-secret-key
```

Start the API:
```bash
uvicorn main:app --reload
```

### 3 — Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** 🚀

### 4 — Run tests

```bash
cd backend
pytest test_cost_detector.py -v
```

---

## 🔌 API Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/signup` | — | Register → returns JWT |
| `POST` | `/api/auth/login` | — | Login → returns JWT |
| `GET` | `/api/resource-groups` | JWT | List Azure resource groups |
| `POST` | `/api/analyze` | JWT | Start cost analysis |
| `GET` | `/api/analysis/{id}` | JWT | Get analysis result |
| `GET` | `/api/history` | JWT | All past analyses |
| `WS` | `/ws/progress/{id}` | — | Live progress stream |

Interactive docs available at **http://localhost:8000/docs**

---

## 🏗 Architecture

```
Browser (React + Vite)
    │
    ├── POST /api/analyze  ──────────────────────────────────────┐
    │                                                            ▼
    └── WS /ws/progress/{id}                            FastAPI Backend
              │                                                  │
              │  Progress messages                    ┌──────────┴──────────┐
              │  ← "Scanning..."                      │                     │
              │  ← "AI analyzing..."                  ▼                     ▼
              │  ← "Complete"              azure_scanner.py         asyncpg (PostgreSQL)
              │                                       │               stores users +
              │                                       ▼               analyses
              │                            cost_detector.py
              │                            (10 rule checks)
              │                                       │
              │                                       ▼
              │                              ai_analyzer.py
              │                           (GPT-4o enrichment)
              │                                       │
              └───────────────────────────────────────┘
                              Report rendered
```

---

## 💡 Example Report Output

```json
{
  "summary": "3 high-severity issues found with estimated savings of $340/month",
  "issues": [
    {
      "resource_name": "api-server-vm",
      "issue_type": "over-provisioned",
      "severity": "high",
      "explanation": "VM is Standard_D16s_v3 (16 vCPUs) with avg CPU < 5%",
      "estimated_monthly_savings": "$210-$280",
      "fix_command": "az vm resize --name api-server-vm --resource-group prod-rg --size Standard_D4s_v5"
    }
  ],
  "total_estimated_savings": "$300-$400/month",
  "quick_wins": ["Delete orphaned disk saving $18/month", "Downsize api-server-vm"]
}
```

---

## 🤝 Contributing

```bash
# Fork the repo, then:
git checkout -b feature/your-feature
git commit -m "feat: add your feature"
git push origin feature/your-feature
# Open a Pull Request
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with ❤️ using **FastAPI · React · GPT-4o · Azure**

⭐ Star this repo if it helped you save on cloud costs!

</div>