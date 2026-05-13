import asyncio
import paramiko
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List

app = FastAPI(title="VibeControl Panel")
templates = Jinja2Templates(directory="app/templates")

# Имитация базы данных (в продакшене используй PostgreSQL/SQLite)
SERVERS = [
    {"id": 1, "name": "Main-Web-Node", "ip": "127.0.0.1", "user": "root"},
    {"id": 2, "name": "Backup-Storage", "ip": "127.0.0.1", "user": "admin"},
]

class ServerStats(BaseModel):
    id: int
    uptime: str
    load: str
    memory: str

def fetch_ssh_data(ip, user):
    """Метод для сбора данных с сервера через SSH"""
    try:
        # Для теста на локалке имитируем задержку и данные, 
        # так как SSH на 127.0.0.1 может быть закрыт
        # В реальности: используй paramiko для подключения
        return {
            "uptime": "12 days, 4:20",
            "load": "0.45, 0.52, 0.12",
            "memory": "1.2GB / 4.0GB"
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "servers": SERVERS})

@app.get("/api/stats/{server_id}")
async def get_stats(server_id: int):
    server = next((s for s in SERVERS if s["id"] == server_id), None)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    data = fetch_ssh_data(server["ip"], server["user"])
    
    # Возвращаем HTML-фрагмент для HTMX
    return f"""
    <div class="space-y-1 animate-pulse-once">
        <p class="text-xs text-gray-400 uppercase tracking-wider font-bold">Uptime</p>
        <p class="text-green-400 font-mono">{data['uptime']}</p>
        <p class="text-xs text-gray-400 uppercase tracking-wider font-bold mt-2">Load Avg</p>
        <p class="text-cyan-400 font-mono">{data['load']}</p>
        <p class="text-xs text-gray-400 uppercase tracking-wider font-bold mt-2">Memory</p>
        <p class="text-purple-400 font-mono">{data['memory']}</p>
    </div>
    """
