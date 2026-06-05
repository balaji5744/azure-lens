import os
import asyncio
from contextlib import asynccontextmanager
from typing import Annotated

import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr

import db
from azure_scanner import list_resource_groups, list_resources
from ai_analyzer import analyze_costs

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.connections: dict[int, list[WebSocket]] = {}

    async def connect(self, analysis_id: int, ws: WebSocket):
        await ws.accept()
        self.connections.setdefault(analysis_id, []).append(ws)

    def disconnect(self, analysis_id: int, ws: WebSocket):
        if analysis_id in self.connections:
            self.connections[analysis_id].discard(ws)

    async def send(self, analysis_id: int, message: str):
        for ws in list(self.connections.get(analysis_id, [])):
            try:
                await ws.send_text(message)
            except Exception:
                pass


manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init_db()
    yield


app = FastAPI(title="AI Cloud Cost Detective", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


# ---------- Auth helpers ----------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_jwt(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_jwt(token: str) -> int:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]):
    user_id = decode_jwt(credentials.credentials)
    user = await db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ---------- Schemas ----------

class SignupRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class AnalyzeRequest(BaseModel):
    resource_group: str


# ---------- Auth routes ----------

@app.post("/api/auth/signup")
async def signup(body: SignupRequest):
    existing = await db.get_user_by_email(body.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    password_hash = hash_password(body.password)
    user = await db.create_user(body.email, password_hash)
    token = create_jwt(user["id"])
    return {"token": token, "email": user["email"]}


@app.post("/api/auth/login")
async def login(body: LoginRequest):
    user = await db.get_user_by_email(body.email)
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_jwt(user["id"])
    return {"token": token, "email": user["email"]}


# ---------- Azure routes ----------

@app.get("/api/resource-groups")
async def get_resource_groups(current_user=Depends(get_current_user)):
    try:
        groups = list_resource_groups()
        return {"resource_groups": groups}
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/analyze")
async def analyze(body: AnalyzeRequest, current_user=Depends(get_current_user)):
    user_id = current_user["id"]
    analysis_id = await db.create_analysis(user_id, body.resource_group)

    async def run_analysis():
        try:
            await manager.send(analysis_id, "Fetching resource groups...")
            await asyncio.sleep(0.3)

            await manager.send(analysis_id, f"Scanning resources in {body.resource_group}...")
            resources = list_resources(body.resource_group)
            await db.update_analysis(analysis_id, resources_scanned=len(resources))

            await manager.send(analysis_id, "Analyzing costs with AI...")
            result = analyze_costs(resources)

            await manager.send(analysis_id, "Storing results...")
            issues_found = len(result.get("issues", []))
            savings = result.get("total_estimated_savings", "N/A")
            await db.update_analysis(
                analysis_id,
                issues_found=issues_found,
                estimated_savings=savings,
                analysis_result=result,
                status="complete",
            )

            await manager.send(analysis_id, "Analysis complete")
        except Exception as e:
            await db.update_analysis(analysis_id, status="failed")
            await manager.send(analysis_id, f"Error: {str(e)}")

    asyncio.create_task(run_analysis())
    return {"analysis_id": analysis_id}


@app.get("/api/analysis/{analysis_id}")
async def get_analysis(analysis_id: int, current_user=Depends(get_current_user)):
    analysis = await db.get_analysis_by_id(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    if analysis["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Forbidden")
    return analysis


@app.get("/api/history")
async def get_history(current_user=Depends(get_current_user)):
    analyses = await db.get_analyses_for_user(current_user["id"])
    # Convert datetime to string for JSON serialization
    for a in analyses:
        if "created_at" in a and a["created_at"]:
            a["created_at"] = a["created_at"].isoformat()
    return {"analyses": analyses}


# ---------- WebSocket ----------

@app.websocket("/ws/progress/{analysis_id}")
async def websocket_progress(ws: WebSocket, analysis_id: int):
    await manager.connect(analysis_id, ws)
    try:
        while True:
            await ws.receive_text()  # keep alive
    except WebSocketDisconnect:
        manager.disconnect(analysis_id, ws)
