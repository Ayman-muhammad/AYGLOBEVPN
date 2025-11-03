from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import get_db, engine
import models
from vpn_manager import VPNManager
from tunnel_manager import TunnelManager
from free_configs import FreeConfigManager
from config import settings

app = FastAPI(title="KenApp VPN Backend", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
models.Base.metadata.create_all(bind=engine)

# Managers
vpn_manager = VPNManager()
tunnel_manager = TunnelManager()
free_configs = FreeConfigManager()

@app.get("/")
async def root():
    return {"message": "KenApp VPN Backend", "status": "running"}

@app.get("/api/v1/status")
async def status():
    return {
        "status": "online",
        "servers_available": len(free_configs.get_available_servers()),
        "active_tunnels": tunnel_manager.get_active_tunnel_count()
    }

@app.post("/api/v1/vpn/register")
async def register_device(device_id: str):
    return await vpn_manager.register_device(device_id)

@app.get("/api/v1/vpn/config/{device_id}")
async def get_vpn_config(device_id: str):
    return await vpn_manager.get_config(device_id)

@app.post("/api/v1/tunnel/create")
async def create_tunnel(device_id: str, target_host: str = "kenapp.com"):
    return await tunnel_manager.create_tunnel(device_id, target_host)

@app.get("/api/v1/servers/free")
async def get_free_servers():
    return free_configs.get_available_servers()

@app.get("/api/v1/stats/{device_id}")
async def get_stats(device_id: str):
    return await vpn_manager.get_user_stats(device_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
