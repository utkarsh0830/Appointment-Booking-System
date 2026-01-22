from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from .database import engine, Base
from .routers import users, appointments
from .websockets import manager

app = FastAPI(title="FastAPI Appointment System")

# Initialize DB (For dev purposes, usually done via Alembic)
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(users.router)
app.include_router(appointments.router)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # Keep connection open
    except WebSocketDisconnect:
        manager.disconnect(websocket)