# 1. On part d'une version légère de Python 3.10
FROM python:3.10-slim

# 2. On définit le dossier de travail à l'intérieur du conteneur
WORKDIR /app

# 3. Installation des dépendances système
# ffmpeg est obligatoire pour fusionner les audios
# curl servira pour les healthchecks (vérifier que ça tourne)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 4. Copie des dépendances Python et installation
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copie de tout le code source dans le conteneur
COPY . .

# 6. On expose le port (juste informatif)
EXPOSE 8000

# Par défaut, on ne lance rien ici, c'est le docker-compose qui décidera
# si on lance l'API ou le Worker