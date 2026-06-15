from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api.v1 import aqi
from app.scheduler.jobs import start_scheduler, stop_scheduler
from app.api.v1 import aqi, analytics
from app.api.v1 import aqi, analytics, predictions



@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()       # runs on startup
    yield
    stop_scheduler()        # runs on shutdown

app = FastAPI(
    title="Delhi Air Guardian API",
    version="1.0.0",
    description="AI-Powered Air Quality Monitoring for Delhi",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(aqi.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(aqi.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(predictions.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"status": "ok", "project": "Delhi Air Guardian"}

@app.get("/health")
def health():
    return {"status": "healthy"}