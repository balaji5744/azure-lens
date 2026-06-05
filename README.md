<div align="center">

```
 █████╗ ███████╗██╗   ██╗██████╗ ███████╗    ██╗     ███████╗███╗   ██╗███████╗
██╔══██╗╚══███╔╝██║   ██║██╔══██╗██╔════╝    ██║     ██╔════╝████╗  ██║██╔════╝
███████║  ███╔╝ ██║   ██║██████╔╝█████╗      ██║     █████╗  ██╔██╗ ██║███████╗
██╔══██║ ███╔╝  ██║   ██║██╔══██╗██╔══╝      ██║     ██╔══╝  ██║╚██╗██║╚════██║
██║  ██║███████╗╚██████╔╝██║  ██║███████╗    ███████╗███████╗██║ ╚████║███████║
╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝    ╚══════╝╚══════╝╚═╝  ╚═══╝╚══════╝
```

# ⚡ AzureLens — AI Azure Cost Intelligence

**Stop overpaying for cloud. Start seeing clearly.**

*A full-stack AI application that scans your Azure resources, detects cost waste using rule-based detectors + GPT-4o, and hands you the exact CLI commands to fix every issue — in under 60 seconds.*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactjs.org)
[![OpenAI](https://img.shields.io/badge/GPT--4o-Powered-412991?style=flat-square&logo=openai&logoColor=white)](https://openai.com)
[![Azure](https://img.shields.io/badge/Azure-CLI-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)](https://azure.microsoft.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)](LICENSE)

[Features](#-features) · [How It Works](#-how-it-works) · [Quick Start](#-quick-start) · [Architecture](#-architecture) · [API Reference](#-api-reference) · [Push to GitHub](#-push-to-github)

</div>

---

## 🔍 What is AzureLens?

AzureLens is an **AI-powered Azure cost auditor** built as a full-stack web application. It connects to your Azure account via the Azure CLI, scans every resource in a Resource Group, runs 10 rule-based cost detectors, then sends the findings to GPT-4o for deeper analysis — all surfaced in a real-time, glassmorphism UI.

> Think of it as hiring a **cloud cost engineer for 5 cents per scan** instead of $150/hour.

### The problem it solves

Most teams unknowingly waste 20–40% of their Azure bill on:
- VMs running 24/7 that only need 5% CPU
- Orphaned disks left behind after deleting VMs
- Static public IPs reserved but attached to nothing
- Load balancers with no backends still billing monthly
- Storage accounts using geo-redundancy for dev/test data

AzureLens finds all of this automatically and tells you exactly what to run to fix it.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **Dual Detection Engine** | 10 rule-based detectors run first, then GPT-4o enriches and extends the findings |
| ⚡ **Real-time Progress** | WebSocket-powered live status bar — watch the analysis happen step by step |
| 🔐 **JWT Auth** | Secure signup/login with bcrypt password hashing and JWT tokens |
| 📊 **Rich Reports** | Severity breakdown chart, savings estimates, per-issue explanations |
| 🖥️ **Copy-paste Fix Commands** | Every issue comes with the exact `az` CLI command to resolve it |
| 📜 **Analysis History** | Full history of all past scans per user account |
| 🎨 **Neon Dark UI** | Glassmorphism + neon glow design inspired by uiverse.io |
| 🧪 **40+ Unit Tests** | Full pytest coverage for every cost detector |

---

## 🕵️ What AzureLens Detects

```
┌─────────────────────────────────────────────────────────────────┐
│  AZURE-LENS DETECTION ENGINE — 10 DETECTORS                      │
├──────────────────────────┬────────────┬────────────────────────┤
│  Detector                │ Severity   │ What It Catches        │
├──────────────────────────┼────────────┼────────────────────────┤
│  Oversized VMs           │ 🔴 High    │ 8+ vCPU SKUs           │
│  LB Without Backends     │ 🔴 High    │ Idle load balancers    │
│  Permissive NSGs         │ 🔴 High    │ 0.0.0.0/0 on SSH/RDP   │
│  Orphaned Disks          │ 🟡 Medium  │ Unattached disks       │
│  Unused Static IPs       │ 🟡 Medium  │ Reserved, unattached   │
│  Geo-Redundant Storage   │ 🟡 Medium  │ Unnecessary GRS/RAGRS  │
│  Unused File Shares      │ 🟡 Medium  │ 100GB+ quota, 0 used   │
│  Stale Hot Blobs         │ 🟢 Low     │ Old data in Hot tier   │
│  Redundant Storage Accts │ 🟢 Low     │ 5+ accounts in one RG  │
│  Oversized OS Disks      │ 🟢 Low     │ OS disks over 256 GB   │
└──────────────────────────┴────────────┴────────────────────────┘
```

---

## 🔄 How It Works

```
User clicks "Run Analysis"
         │
         ▼
POST /api/analyze  ──►  azure_scanner.py
                         az resource list → all resources in RG
                         │
                         ▼
                    cost_detector.py
                    10 rule-based checks → pre_flags[]
                         │
                         ▼
                    ai_analyzer.py
                    GPT-4o receives resources + pre_flags
                    Returns enriched JSON report
                         │
                         ▼
                    db.py → PostgreSQL
                    Saves result to analyses table
                         │
WS /ws/progress/{id} ◄──┘
Live messages pushed at each stage

         ▼
Report page renders:
  • Summary + savings estimate
  • Severity breakdown bar chart
  • Per-issue cards with fix commands
  • Quick wins list
```

---

## 🛠 Tech Stack

```
┌──────────────────┬─────────────────────────────────────────────┐
│  Layer           │  Technology                                  │
├──────────────────┼─────────────────────────────────────────────┤
│  Frontend        │  React 18 + Vite + TypeScript               │
│  Styling         │  Tailwind CSS + custom glassmorphism/neon    │
│  Fonts           │  Orbitron · Syne · Fira Code                │
│  Backend         │  Python FastAPI + asyncio + uvicorn         │
│  Auth            │  JWT (PyJWT) + bcrypt                       │
│  Cloud Scanning  │  Azure CLI via subprocess                   │
│  AI Engine       │  OpenAI GPT-4o (chat completions)           │
│  Database        │  Azure PostgreSQL Flexible (asyncpg)        │
│  Realtime        │  FastAPI WebSocket                          │
│  Testing         │  pytest — 40+ unit tests                    │
└──────────────────┴─────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
azure-lens/
│
├── backend/
│   ├── main.py                # FastAPI app — all routes, WebSocket, auth
│   ├── azure_scanner.py       # Azure CLI wrapper — lists RGs and resources
│   ├── ai_analyzer.py         # Two-stage: rule detectors → GPT-4o
│   ├── cost_detector.py       # 10 rule-based cost detectors
│   ├── db.py                  # PostgreSQL — users + analyses tables
│   ├── test_cost_detector.py  # 40+ pytest unit tests
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── tailwind.config.js
    ├── vite.config.ts
    └── src/
        ├── App.tsx                      # Router + protected route guard
        ├── api.ts                       # API client + WebSocket helper
        ├── index.css                    # Glassmorphism + neon global styles
        ├── pages/
        │   ├── Login.tsx                # Auth form — neon input style
        │   ├── Signup.tsx               # Register form
        │   ├── Dashboard.tsx            # RG selector + analysis trigger
        │   ├── Report.tsx               # Full results — severity + fix cmds
        │   └── History.tsx              # Past analyses with status dots
        └── components/
            ├── Navbar.tsx               # Top nav with auth state
            └── ProgressTracker.tsx      # Live WebSocket step indicator
```

---

## ⚡ Quick Start

### Prerequisites

- ✅ [Azure CLI](https://aka.ms/installazurecliwindows) installed and logged in — `az login`
- ✅ Active Azure subscription with at least one Resource Group
- ✅ Azure Database for PostgreSQL (Flexible Server)
- ✅ OpenAI API key from [platform.openai.com](https://platform.openai.com/api-keys)
- ✅ Python 3.10+
- ✅ Node.js 18+

---

### 1 — Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/azure-lens.git
cd azure-lens
```

---

### 2 — Configure the backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your values:

```env
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://user:password@host.postgres.database.azure.com:5432/postgres?sslmode=require
JWT_SECRET=your-super-secret-random-string
```

> ⚠️ If your password contains `@`, URL-encode it as `%40`
> Example: `password@123` → `password%40123`

---

### 3 — Start the backend

```bash
uvicorn main:app --reload
```

Expected output:
```
INFO:  Application startup complete.
INFO:  Uvicorn running on http://127.0.0.1:8000
```

---

### 4 — Start the frontend

```bash
cd ../frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser 🚀

---

### 5 — Run the tests

```bash
cd backend
pytest test_cost_detector.py -v
```

Expected: **40+ tests passing** ✅

---

## 🔌 API Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/signup` | — | Register new user, returns JWT |
| `POST` | `/api/auth/login` | — | Login, returns JWT |
| `GET` | `/api/resource-groups` | JWT | List Azure resource groups |
| `POST` | `/api/analyze` | JWT | Trigger cost analysis |
| `GET` | `/api/analysis/{id}` | JWT | Fetch analysis result |
| `GET` | `/api/history` | JWT | All past analyses for user |
| `WS` | `/ws/progress/{id}` | — | Live progress WebSocket |

Interactive Swagger docs: **http://localhost:8000/docs**

---

## 💡 Sample Report Output

```json
{
  "summary": "3 high-severity issues found with estimated savings of $340/month",
  "total_resources": 12,
  "issues": [
    {
      "resource_name": "api-server-vm",
      "resource_type": "Microsoft.Compute/virtualMachines",
      "issue_type": "over-provisioned",
      "severity": "high",
      "explanation": "VM is Standard_D16s_v3 (16 vCPUs) with average CPU utilization under 5%",
      "estimated_monthly_savings": "$210-$280",
      "fix_command": "az vm resize --name api-server-vm --resource-group prod-rg --size Standard_D4s_v5"
    }
  ],
  "total_estimated_savings": "$300-$400/month",
  "quick_wins": [
    "Delete orphaned disk old-backup-disk — saves $18/month",
    "Downsize api-server-vm from D16s to D4s — saves $220/month"
  ]
}
```

---

## 🚀 Push to GitHub

Follow these steps to publish AzureLens to your own GitHub account.

### Step 1 — Create a new GitHub repository

1. Go to **https://github.com/new**
2. Set repository name: `azure-lens`
3. Set description: `⚡ AI-powered Azure cloud cost intelligence — GPT-4o + rule-based detectors`
4. Choose **Public** or **Private**
5. **Do NOT** check "Initialize with README" (we already have one)
6. Click **Create repository**

---

### Step 2 — Create a .gitignore file

In your project root, create a `.gitignore` file:

```bash
# In your project root (azure-lens/ folder):
```

Add this content:

```gitignore
# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.venv/
venv/
env/
*.egg-info/
dist/
build/

# Environment variables — NEVER commit these
backend/.env
.env

# Node
node_modules/
frontend/dist/
frontend/.vite/

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
```

---

### Step 3 — Initialize and push

Open PowerShell in your project root folder (`D:\DEVOPS\AI-Cloud-Cost-Detective`):

```powershell
# Initialize git repo
git init

# Add all files
git add .

# Check what will be committed (verify .env is NOT listed)
git status

# Create first commit
git commit -m "feat: initial release — AzureLens AI Azure cost intelligence

- FastAPI backend with JWT auth + bcrypt
- Azure CLI resource scanning
- 10 rule-based cost detectors (cost_detector.py)
- GPT-4o AI enrichment via ai_analyzer.py
- Real-time WebSocket progress tracking
- Azure PostgreSQL storage
- React + Vite + TypeScript frontend
- Glassmorphism neon dark UI (uiverse.io inspired)
- 40+ pytest unit tests"

# Add your GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/azure-lens.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

### Step 4 — Verify on GitHub

Open `https://github.com/YOUR_USERNAME/azure-lens` — you should see:

```
azure-lens/
├── backend/        ✅
├── frontend/       ✅
├── README.md       ✅
└── .gitignore      ✅
```

Make sure `backend/.env` is **NOT** visible — it contains your API keys.

---

### Step 5 — Add GitHub repository description and topics

On your GitHub repo page:
1. Click the ⚙️ gear icon next to "About"
2. Add description: `⚡ AI-powered Azure cloud cost intelligence`
3. Add topics: `azure` `openai` `fastapi` `react` `cost-optimization` `gpt-4o` `devops` `cloud` `typescript` `python`
4. Click **Save changes**

---

## 🏗 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    AZURE-LENS ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐     HTTP/WS      ┌──────────────────────┐ │
│  │   React Frontend │ ◄────────────── ►│   FastAPI Backend    │ │
│  │   (Vite + TS)    │                  │   (Python 3.10+)     │ │
│  │                  │                  │                      │ │
│  │  • Login/Signup  │                  │  • /api/auth/*       │ │
│  │  • Dashboard     │                  │  • /api/analyze      │ │
│  │  • Report        │                  │  • /api/history      │ │
│  │  • History       │                  │  • /ws/progress/{id} │ │
│  └──────────────────┘                  └──────────┬───────────┘ │
│                                                   │             │
│                          ┌────────────────────────┤             │
│                          │                        │             │
│                          ▼                        ▼             │
│               ┌──────────────────┐   ┌────────────────────────┐│
│               │  azure_scanner   │   │  Azure PostgreSQL DB   ││
│               │  (Azure CLI)     │   │  users + analyses      ││
│               └────────┬─────────┘   └────────────────────────┘│
│                        │                                        │
│                        ▼                                        │
│               ┌──────────────────┐                             │
│               │  cost_detector   │                             │
│               │  10 rule checks  │                             │
│               └────────┬─────────┘                             │
│                        │                                        │
│                        ▼                                        │
│               ┌──────────────────┐                             │
│               │   ai_analyzer    │                             │
│               │   GPT-4o API     │                             │
│               └──────────────────┘                             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤝 Contributing

```bash
# Fork this repo on GitHub, then:
git clone https://github.com/YOUR_USERNAME/azure-lens.git
cd azure-lens
git checkout -b feature/your-feature-name

# Make your changes, then:
git add .
git commit -m "feat: describe your change"
git push origin feature/your-feature-name

# Open a Pull Request on GitHub
```

---

## 📄 License

MIT License — free to use, modify, and distribute. See [LICENSE](LICENSE) for full text.

---

<div align="center">

Built with ❤️ using **FastAPI · React · GPT-4o · Azure**

⭐ **Star this repo** if AzureLens helped you find savings on your Azure bill!

</div>