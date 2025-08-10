import base64
import io
import json
import logging
from typing import Dict, Tuple
from PIL import Image
from groq import Groq
from prompts import SYSTEM_PROMPT, USER_PROMPT
from config import settings
from fastapi import HTTPException
import ollama

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

client = Groq(api_key=settings.groq_api_key)


def analyze_image(image_bytes: bytes) -> Dict[str, str]:
    # Encode l'image en Base64
    base64_image = base64.b64encode(image_bytes).decode('utf-8')

    try:
        # Appeler le modèle Groq pour l'analyse
        chat_completion = client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": USER_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}",
                            },
                        },
                    ],
                }
            ],
        )
        # Charger la réponse en tant qu'objet JSON
        analysis_data = chat_completion.choices[0].message.content
        logger.info(f"Received analysis response: {analysis_data}")

        try:
            # Parse JSON safely instead of using eval()
            return json.loads(analysis_data)
        except json.JSONDecodeError as json_err:
            logger.error(f"Failed to parse JSON response: {json_err}")
            # Fallback: try to extract JSON from response if it contains extra text
            try:
                start = analysis_data.find('{')
                end = analysis_data.rfind('}') + 1
                if start != -1 and end != 0:
                    json_str = analysis_data[start:end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, ValueError):
                pass

            # If all parsing fails, return a structured error response
            return {
                "Diagnostique": "Erreur d'analyse",
                "Symptômes": "Impossible d'analyser l'image correctement",
                "Traitement": "Veuillez réessayer avec une autre image"
            }
    except Exception as e:
        logger.error(f"Error during image analysis: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de l'analyse: {str(e)}")


def resize_image_if_needed(image_bytes: bytes, max_size: Tuple[int, int] = None) -> bytes:
    """Redimensionne l'image si nécessaire pour respecter les limites du modèle"""
    if max_size is None:
        max_size = (settings.max_image_width, settings.max_image_height)

    try:
        img = Image.open(io.BytesIO(image_bytes))

        # Vérifier si l'image dépasse la taille maximale
        if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
            img.thumbnail(max_size)

            # Sauvegarder l'image redimensionnée en bytes
            buffered = io.BytesIO()
            img_format = img.format if img.format else 'JPEG'
            img.save(buffered, format=img_format)
            return buffered.getvalue()

        return image_bytes
    except Exception as e:
        logger.error(f"Erreur lors du redimensionnement de l'image: {e}")
        return image_bytes
