from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth, paths

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Career Guidance - Stranger Things Edition")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(paths.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Upside Down of Career Guidance"}
