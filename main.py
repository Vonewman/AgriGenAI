import logging
from typing import Dict
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from config import settings
from utils import analyze_image, resize_image_if_needed

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# Response model


class AnalysisResponse(BaseModel):
    Diagnostique: str
    Symptômes: str
    Traitement: str


# Initialiser l'application FastAPI
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version
)


@app.get("/")
def read_root():
    """Endpoint racine pour vérifier que l'API fonctionne"""
    return {"message": "Bienvenue sur l'API AgriGenAI pour l'analyse de maladies des plantes"}


@app.post("/analyze-image/", response_model=AnalysisResponse)
async def analyze_image_endpoint(file: UploadFile = File(...)) -> AnalysisResponse:
    """
    Analyse une image de plante pour détecter d'éventuelles maladies

    Parameters:
    - file: Image de la plante à analyser

    Returns:
    - JSON contenant le diagnostic, les symptômes et le traitement recommandé
    """

    # Vérifier que le fichier est une image
    if not file.content_type or not file.content_type.startswith("image/"):
        logger.warning(f"Invalid file type uploaded: {file.content_type}")
        raise HTTPException(
            status_code=400,
            detail="Le fichier doit être une image (JPEG, PNG, etc.)"
        )

    # Vérifier la taille du fichier
    max_size_bytes = settings.max_image_size_mb * 1024 * 1024
    if file.size and file.size > max_size_bytes:
        logger.warning(f"File too large: {file.size} bytes")
        raise HTTPException(
            status_code=400,
            detail=f"Le fichier est trop volumineux (max {settings.max_image_size_mb}MB)"
        )

    try:
        logger.info(
            f"Processing image: {file.filename}, type: {file.content_type}")

        # Lire l'image téléchargée
        image_data = await file.read()

        if not image_data:
            raise HTTPException(
                status_code=400,
                detail="Le fichier image est vide"
            )

        image_bytes = resize_image_if_needed(image_data)

        # Analyser l'image
        analysis = analyze_image(image_bytes)

        logger.info("Image analysis completed successfully")
        return AnalysisResponse(**analysis)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during image analysis: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'analyse de l'image: {str(e)}"
        )
