from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from database import engine, Base
from routers import agents, tickets, messages, ai

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Support Copilot API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://frontend:3000",
        "http://frontend:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
app.include_router(messages.router, tags=["messages"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "environment": os.getenv("ENVIRONMENT", "development")}
