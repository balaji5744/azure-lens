import os
import json
import asyncpg

_pool = None


async def get_pool():
    global _pool
    if _pool is None:
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise RuntimeError("DATABASE_URL environment variable is not set")
        _pool = await asyncpg.create_pool(database_url)
    return _pool


async def init_db():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                resource_group TEXT NOT NULL,
                resources_scanned INTEGER DEFAULT 0,
                issues_found INTEGER DEFAULT 0,
                estimated_savings TEXT,
                analysis_result JSONB,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)


# ---------- User queries ----------

async def create_user(email: str, password_hash: str) -> dict:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "INSERT INTO users (email, password_hash) VALUES ($1, $2) RETURNING id, email, created_at",
            email, password_hash,
        )
        return dict(row)


async def get_user_by_email(email: str) -> dict | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM users WHERE email = $1", email)
        return dict(row) if row else None


async def get_user_by_id(user_id: int) -> dict | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT id, email, created_at FROM users WHERE id = $1", user_id)
        return dict(row) if row else None


# ---------- Analysis queries ----------

async def create_analysis(user_id: int, resource_group: str) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "INSERT INTO analyses (user_id, resource_group) VALUES ($1, $2) RETURNING id",
            user_id, resource_group,
        )
        return row["id"]


async def update_analysis(analysis_id: int, **kwargs):
    pool = await get_pool()
    if not kwargs:
        return
    # Build dynamic SET clause
    fields = []
    values = []
    for i, (k, v) in enumerate(kwargs.items(), start=1):
        fields.append(f"{k} = ${i}")
        if isinstance(v, (dict, list)):
            v = json.dumps(v)
        values.append(v)
    values.append(analysis_id)
    query = f"UPDATE analyses SET {', '.join(fields)} WHERE id = ${len(values)}"
    async with pool.acquire() as conn:
        await conn.execute(query, *values)


async def get_analyses_for_user(user_id: int) -> list[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, resource_group, resources_scanned, issues_found, estimated_savings, status, created_at "
            "FROM analyses WHERE user_id = $1 ORDER BY created_at DESC",
            user_id,
        )
        return [dict(r) for r in rows]


async def get_analysis_by_id(analysis_id: int) -> dict | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM analyses WHERE id = $1", analysis_id)
        return dict(row) if row else None
