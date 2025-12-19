from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router as api_router
from fastapi.staticfiles import StaticFiles  # <--- AJOUT

# Initialisation de l'application
app = FastAPI(
    title="YouTube Audio Merger API",
    description="API pour télécharger et fusionner des audios YouTube",
    version="1.0.0"
)
# --- AJOUT ---
# On monte le dossier static sur l'URL /static
app.mount("/static", StaticFiles(directory="app/static"), name="static")
# -------------
# Configuration des CORS (Sécurité pour autoriser le frontend externe)
# Pour l'instant on autorise tout ("*") pour le dev, on restreindra plus tard.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://jeevapathai.fr/"],  # À remplacer par l'URL de ton blog plus tard
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- AJOUT ---
# On inclut les routes que tu viens de créer
app.include_router(api_router, prefix="/api")
# -------------

@app.get("/")
def read_root():
    """Route de santé pour vérifier que l'API tourne."""
    return {"status": "online", "message": "YouTube Merger API is running"}