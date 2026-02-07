import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import FRONTEND_URL
from app.api.routes import chat, personalize, translate

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")


app = FastAPI(
    title="Physical AI Textbook API",
    description="Backend API for the Physical AI & Humanoid Robotics textbook",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        FRONTEND_URL,
        "http://localhost:3000",
        "https://harisrehman155.github.io",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(personalize.router)
app.include_router(translate.router)


@app.get("/")
async def root():
    return {"message": "Physical AI Textbook API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
