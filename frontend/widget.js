(function() {
    // --- CONFIGURATION ---
    const API_BASE_URL = "https://yt-merger-jpt.ponnoucloud.org"; // REMPLACE CECI !
    
    // --- STYLES CSS (Injectés dynamiquement) ---
    const style = document.createElement('style');
    style.textContent = `
        #yt-merger-container { font-family: sans-serif; border: 2px dashed #ccc; padding: 20px; text-align: center; background: #f9f9f9; border-radius: 8px; max-width: 500px; margin: 0 auto; }
        #yt-merger-container.dragover { border-color: #3b82f6; background: #eff6ff; }
        .yt-input-group { display: flex; gap: 10px; margin-bottom: 10px; }
        .yt-input { flex-grow: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        .yt-btn { padding: 8px 16px; cursor: pointer; border: none; border-radius: 4px; font-weight: bold; }
        .yt-btn-add { background: #e5e7eb; color: #000; }
        .yt-btn-generate { background: #ef4444; color: white; width: 100%; margin-top: 10px; font-size: 16px; }
        .yt-btn-download { background: #22c55e; color: white; display: inline-block; text-decoration: none; padding: 10px 20px; margin-top: 15px; border-radius: 4px; }
        #yt-url-list { list-style: none; padding: 0; margin: 15px 0; text-align: left; }
        #yt-url-list li { background: #fff; border: 1px solid #eee; padding: 5px 10px; margin-bottom: 5px; display: flex; justify-content: space-between; align-items: center; }
        .yt-remove { color: red; cursor: pointer; margin-left: 10px; }
        #yt-status { margin-top: 15px; font-weight: bold; color: #555; }
        .loader { border: 4px solid #f3f3f3; border-top: 4px solid #ef4444; border-radius: 50%; width: 20px; height: 20px; animation: spin 1s linear infinite; display: inline-block; vertical-align: middle; margin-right: 10px;}
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    `;
    document.head.appendChild(style);

    // --- HTML ---
    const container = document.getElementById('youtube-merger-widget');
    if (!container) { console.error("Div #youtube-merger-widget introuvable"); return; }

    container.innerHTML = `
        <div id="yt-merger-container">
            <h3>YouTube Audio Merger</h3>
            <p>Glissez des liens ou ajoutez-les ci-dessous</p>
            
            <div class="yt-input-group">
                <input type="text" id="yt-input" class="yt-input" placeholder="Coller un lien YouTube ici...">
                <button id="yt-add-btn" class="yt-btn yt-btn-add">Ajouter</button>
            </div>

            <ul id="yt-url-list"></ul>
            
            <button id="yt-generate-btn" class="yt-btn yt-btn-generate">Générer le MP3</button>
            <div id="yt-status"></div>
        </div>
    `;

    // --- LOGIQUE ---
    const input = document.getElementById('yt-input');
    const addBtn = document.getElementById('yt-add-btn');
    const list = document.getElementById('yt-url-list');
    const generateBtn = document.getElementById('yt-generate-btn');
    const statusDiv = document.getElementById('yt-status');
    const dropZone = document.getElementById('yt-merger-container');

    let urls = [];

    // Ajouter une URL
    function addUrl(url) {
        if (!url || !url.includes('youtube.com') && !url.includes('youtu.be')) {
            alert("Lien YouTube invalide");
            return;
        }
        urls.push(url);
        renderList();
        input.value = '';
    }

    // Afficher la liste
    function renderList() {
        list.innerHTML = '';
        urls.forEach((url, index) => {
            const li = document.createElement('li');
            li.innerHTML = `<span style="font-size:12px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width: 300px;">${url}</span> <span class="yt-remove" data-index="${index}">✖</span>`;
            list.appendChild(li);
        });
        
        // Gérer les clics sur supprimer
        document.querySelectorAll('.yt-remove').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const idx = e.target.getAttribute('data-index');
                urls.splice(idx, 1);
                renderList();
            });
        });
    }

    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        const data = e.dataTransfer.getData('text');
        if (data) addUrl(data);
    });

    addBtn.addEventListener('click', () => addUrl(input.value));

    // Lancer la génération
    generateBtn.addEventListener('click', async () => {
        if (urls.length === 0) return alert("Ajoutez au moins une vidéo !");
        
        generateBtn.disabled = true;
        generateBtn.style.opacity = "0.5";
        statusDiv.innerHTML = '<div class="loader"></div> Envoi de la demande...';

        try {
            const response = await fetch(`${API_BASE_URL}/api/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ urls: urls })
            });
            const data = await response.json();
            
            if (data.task_id) {
                pollStatus(data.task_id);
            } else {
                throw new Error("Pas d'ID de tâche reçu");
            }
        } catch (error) {
            console.error(error);
            statusDiv.innerHTML = `<span style="color:red">Erreur: ${error.message}</span>`;
            generateBtn.disabled = false;
        }
    });

    // Vérifier le statut (Polling)
    async function pollStatus(taskId) {
        const interval = setInterval(async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/api/status/${taskId}`);
                const data = await res.json();

                if (data.status === 'processing') {
                    statusDiv.innerHTML = `<div class="loader"></div> ${data.progress || 'Traitement en cours...'}`;
                } else if (data.status === 'completed') {
                    clearInterval(interval);
                    statusDiv.innerHTML = `✅ Terminé ! <br> <a href="${API_BASE_URL}/api/download/${taskId}" class="yt-btn-download" target="_blank">Télécharger le MP3</a>`;
                    generateBtn.disabled = false;
                    generateBtn.style.opacity = "1";
                    urls = []; // Reset
                    renderList();
                } else if (data.status === 'failed') {
                    clearInterval(interval);
                    statusDiv.innerHTML = `<span style="color:red">Échec : ${data.error}</span>`;
                    generateBtn.disabled = false;
                }
            } catch (e) {
                clearInterval(interval);
                statusDiv.innerHTML = "Erreur de connexion au serveur.";
            }
        }, 2000); // Vérifie toutes les 2 secondes
    }
})();