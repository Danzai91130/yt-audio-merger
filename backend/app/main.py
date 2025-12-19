from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Initialisation de l'application
app = FastAPI(
    title="YouTube Audio Merger API",
    description="API pour télécharger et fusionner des audios YouTube",
    version="1.0.0"
)

# Configuration des CORS (Sécurité pour autoriser le frontend externe)
# Pour l'instant on autorise tout ("*") pour le dev, on restreindra plus tard.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À remplacer par l'URL de ton blog plus tard
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    """Route de santé pour vérifier que l'API tourne."""
    return {"status": "online", "message": "YouTube Merger API is running"}