import os
import sqlite3
from datetime import datetime
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")
DB_PATH = "leads.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                service TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Lead CRM + Telegram Integration", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


async def send_telegram_message(text: str) -> bool:
    if not BOT_TOKEN or not CHAT_ID:
        return False
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(url, json=payload)
        return resp.status_code == 200


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/api/leads")
async def create_lead(
    name: str = Form(...),
    phone: str = Form(...),
    service: str = Form(...),
    note: str = Form(""),
):
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO leads (name, phone, service, note, created_at) VALUES (?, ?, ?, ?, ?)",
            (name.strip(), phone.strip(), service.strip(), note.strip(), created_at),
        )
        lead_id = cursor.lastrowid
        conn.commit()

    tg_text = (
        f"<b>Yangi ariza #{lead_id}</b>\n\n"
        f"<b>Ism:</b> {name.strip()}\n"
        f"<b>Telefon:</b> {phone.strip()}\n"
        f"<b>Xizmat:</b> {service.strip()}\n"
        f"<b>Izoh:</b> {note.strip() or '—'}\n"
        f"<b>Vaqt:</b> {created_at}"
    )
    tg_sent = await send_telegram_message(tg_text)

    return JSONResponse({
        "ok": True,
        "lead_id": lead_id,
        "telegram_sent": tg_sent,
        "message": "Arizangiz qabul qilindi!"
    })


@app.get("/api/leads")
async def list_leads():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM leads ORDER BY id DESC LIMIT 50").fetchall()
    return [dict(r) for r in rows]