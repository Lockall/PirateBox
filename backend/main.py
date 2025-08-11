import os
import shutil
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

# Définir le chemin absolu pour le dossier d'uploads
# __file__ est le chemin du script actuel (main.py)
# os.path.dirname(__file__) est le dossier 'backend'
# os.path.join(..., '..', 'uploads') remonte d'un niveau et va dans 'uploads'
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")

# S'assurer que le dossier d'upload existe au démarrage
os.makedirs(UPLOADS_DIR, exist_ok=True)


@app.get("/")
def read_root():
    """Endpoint racine de l'API."""
    return {"message": "Bienvenue sur l'API de Piratebox-reborn!"}


@app.post("/upload/")
async def create_upload_file(file: UploadFile = File(...)):
    """
    Endpoint pour téléverser un fichier.
    Sécurité de base : empêche les noms de fichiers contenant '..' ou '/'.
    """
    if ".." in file.filename or "/" in file.filename:
        raise HTTPException(status_code=400, detail="Nom de fichier invalide.")

    filepath = os.path.join(UPLOADS_DIR, file.filename)

    try:
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    finally:
        file.file.close()

    return {"filename": file.filename, "content_type": file.content_type}


@app.get("/files/", response_model=List[str])
def list_files():
    """
    Liste les fichiers dans le dossier d'uploads.
    Exclut le fichier .keep et les sous-dossiers.
    """
    files = []
    for filename in os.listdir(UPLOADS_DIR):
        if os.path.isfile(os.path.join(UPLOADS_DIR, filename)) and filename != '.keep':
            files.append(filename)
    return files


@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Télécharge un fichier. Renvoie une FileResponse si le fichier existe.
    Sécurité de base : empêche les noms de fichiers contenant '..' ou '/'.
    """
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Nom de fichier invalide.")

    filepath = os.path.join(UPLOADS_DIR, filename)

    if os.path.exists(filepath) and os.path.isfile(filepath):
        return FileResponse(filepath)

    raise HTTPException(status_code=404, detail="Fichier non trouvé")
