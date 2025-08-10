
# Project Overview

This project, AgriGenAI, is an AI-powered plant disease analysis API. It uses a FastAPI backend to receive plant images, processes them, and then uses the Groq API with a Llama-4 model to analyze the image and return a diagnosis, symptoms, and treatment recommendations. The application is configured to be run with `uvicorn`.

# Building and Running

**1. Installation:**

The project uses `uv` for package management. To install the dependencies, run:

```bash
uv pip install -r requirements.txt 
```

**2. Running the Application:**

To run the FastAPI application, use the following command:

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

**3. API Endpoints:**

*   `GET /`: A welcome endpoint to check if the API is running.
*   `POST /analyze-image/`: The main endpoint for analyzing plant images. It accepts a single image file as input and returns a JSON response with the analysis.

# Development Conventions

*   **Configuration:** The application uses a `config.py` file with Pydantic settings to manage configuration. Environment variables can be set in a `.env` file.
*   **Linting and Formatting:** The project uses `ruff` for linting and formatting. The configuration is in `pyproject.toml`.
*   **Type Checking:** `mypy` is used for static type checking. The configuration is in `pyproject.toml`.
*   **Testing:** The project is set up for testing with `pytest` and `pytest-asyncio`.
*   **Dependencies:** Project dependencies are managed in `pyproject.toml`.
