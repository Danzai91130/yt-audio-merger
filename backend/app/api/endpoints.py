from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl
from typing import List
from celery.result import AsyncResult
from pathlib import Path

# --- CORRECTION DE L'IMPORT ---
# On importe la variable 'celery_app' depuis le fichier 'app.worker.celery_app'
# On la renomme 'celery_worker' pour éviter toute confusion avec le nom du module
from app.worker.celery_app import celery_app as celery_worker
from app.tasks import process_audio_merge
# On utilise APIRouter au lieu de FastAPI()
router = APIRouter()

# Modèle de données pour valider l'entrée
# L'utilisateur enverra : { "urls": ["http://...", "http://..."] }
class GenerateRequest(BaseModel):
    urls: List[HttpUrl]

@router.post("/generate")
def start_generation(payload: GenerateRequest):
    """
    Reçoit les URLs, lance la tâche Celery et retourne l'ID.
    """
    
    # 1. On convertit les objets HttpUrl en simples strings pour le worker
    url_list_as_strings = [str(url) for url in payload.urls]
    
    # 2. On lance la tâche asynchrone
    task = process_audio_merge.delay(url_list_as_strings)
    
    # 3. On retourne l'ID pour le suivi
    return {"task_id": task.id, "status": "submitted"}

@router.get("/status/{task_id}")
def get_status(task_id: str):
    # On utilise 'celery_worker' (notre variable renommée)
    task_result = AsyncResult(task_id, app=celery_worker)
    
    if task_result.state == 'PENDING':
        return {"status": "processing", "progress": "Waiting for worker..."}
    elif task_result.state == 'STARTED':
        return {"status": "processing", "progress": "Downloading/Merging..."}
    elif task_result.state == 'SUCCESS':
        return {"status": "completed", "result": task_result.result}
    elif task_result.state == 'FAILURE':
        return {"status": "failed", "error": str(task_result.result)}
    
    return {"status": task_result.state}

@router.get("/download/{task_id}")
def download_file(task_id: str):
    # Utilisation du chemin absolu /storage (volume Docker)
    storage_dir = Path("/storage")
    file_path = storage_dir / task_id / "final_mix.mp3"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Fichier introuvable.")

    return FileResponse(
        path=file_path, 
        filename="mon_mix_youtube.mp3", 
        media_type="audio/mpeg"
    )