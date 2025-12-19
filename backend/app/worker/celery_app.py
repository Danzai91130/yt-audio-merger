import os
from celery import Celery

# On pointe vers Redis (localhost pour l'instant)
# On cherche la variable d'env, sinon on utilise localhost par défaut (pour tes tests locaux hors docker)
redis_url = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")

celery_app = Celery(
    'youtube_merger_worker', # Le nom du worker
    broker=redis_url,        # La boite aux lettres (pour recevoir les tâches)
    backend=redis_url,       # Le stockage des résultats (pour dire "c'est fini")
    include=['app.tasks']    # <--- TRES IMPORTANT : charge le fichier tasks.py
)

# Configuration optionnelle pour rendre Celery plus robuste
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Europe/Paris',
    enable_utc=True,
)