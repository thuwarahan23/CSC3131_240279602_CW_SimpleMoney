from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Welcome to PennyTrack"}

@app.get("/health")
def health():
    return {"status": "ok"}