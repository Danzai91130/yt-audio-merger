import os
import uuid
import subprocess
from pathlib import Path
import yt_dlp
from app.worker.celery_app import celery_app

# On définit où stocker les fichiers par rapport au dossier du projet
# Cela créera un dossier "storage" à la racine de ton projet
BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = BASE_DIR / "storage"

@celery_app.task(bind=True)
def process_audio_merge(self, urls: list):
    # 1. Création d'un dossier unique pour cette tâche
# Au lieu de créer un ID aléatoire : task_id = str(uuid.uuid4())
    # On récupère l'ID réel de la tâche Celery
    task_id = self.request.id 
    # ------------------------

    job_dir = STORAGE_DIR / task_id
    job_dir.mkdir(parents=True, exist_ok=True)
    downloaded_files = []

    # 2. Configuration de yt-dlp pour convertir direct en MP3
    ydl_opts = {
        'format': 'bestaudio/best',
        # C'est ici la magie pour avoir du MP3 : on utilise un post-processeur
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        # On sauvegarde dans le dossier unique avec un nom simple (id de la video)
        'outtmpl': str(job_dir / '%(id)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
    }

    # 3. Téléchargement et récupération des chemins
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for url in urls:
            try:
                # extract_info avec download=True télécharge ET retourne les infos
                info = ydl.extract_info(url, download=True)
                
                # On reconstruit le nom du fichier MP3 final
                # info['id'] est l'ID youtube. Le post-processor a changé l'ext en .mp3
                filename = f"{info['id']}.mp3"
                filepath = job_dir / filename
                
                downloaded_files.append(str(filepath))
            except Exception as e:
                print(f"Erreur sur {url}: {e}")

    if not downloaded_files:
        return {"error": "Aucun fichier téléchargé"}

    # 4. Création du fichier 'mylist.txt' pour FFmpeg
    # FFmpeg a besoin d'un fichier texte qui liste les fichiers à coller
    # Format requis dans le txt : file '/chemin/vers/audio.mp3'
    list_file_path = job_dir / "inputs.txt"
    with open(list_file_path, 'w') as f:
        for path in downloaded_files:
            # On doit échapper les quote simples si jamais y'en a dans le path
            safe_path = path.replace("'", "'\\''") 
            f.write(f"file '{safe_path}'\n")

    # 5. Fusion avec FFmpeg via subprocess
    output_mp3 = job_dir / "final_mix.mp3"
    
    # La commande équivalente shell : 
    # ffmpeg -f concat -safe 0 -i inputs.txt -c copy final_mix.mp3
    cmd = [
        "ffmpeg",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_file_path),
        "-c", "copy",
        str(output_mp3)
    ]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        return {"error": "Erreur lors de la fusion ffmpeg"}

    # 6. Nettoyage (Optionnel mais recommandé)
    # On supprime les fichiers individuels et le txt, on garde juste le final
    for f in downloaded_files:
        try:
            os.remove(f)
        except: pass
    os.remove(list_file_path)

    # On retourne le chemin absolu du fichier final
    return str(output_mp3)