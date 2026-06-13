from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import aqi

app = FastAPI(
    title="Delhi Air Guardian API",
    version="1.0.0",
    description="AI-Powered Air Quality Monitoring for Delhi"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(aqi.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"status": "ok", "project": "Delhi Air Guardian"}

@app.get("/health")
def health():
    return {"status": "healthy"}