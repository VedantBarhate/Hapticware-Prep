from fastapi import FastAPI
from app.db import engine, Base
import uvicorn
from app.routes import agents

app = FastAPI()

app.include_router(agents.router)

# Ensure tables exist (safe fallback, though we already created via script)
Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API is running"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)