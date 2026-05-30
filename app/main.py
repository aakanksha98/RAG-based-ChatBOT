from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.chunking import chunk_sections
from app.config import BASE_DIR, settings
from app.document_loader import extract_sections, validate_file_name
from app.embeddings import embed_texts
from app.models import ChatRequest, ChatResponse, UploadResponse
from app.rag import answer_question
from app.vector_store import index_chunks


FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="Company Knowledge Chatbot")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    try:
        file_name = validate_file_name(file.filename or "")
        content = await file.read()
        sections = extract_sections(file_name, content)
        chunks = chunk_sections(sections)
        if not chunks:
            raise ValueError("No readable text chunks were created from this file.")

        settings.documents_path.mkdir(parents=True, exist_ok=True)
        destination = _unique_destination(settings.documents_path / file_name)
        destination.write_bytes(content)

        embeddings = embed_texts([chunk.text for chunk in chunks])
        documents_indexed = index_chunks(chunks, embeddings)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Upload failed while indexing the document.") from exc

    return UploadResponse(
        success=True,
        file_name=file_name,
        chunks_created=len(chunks),
        documents_indexed=documents_indexed,
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, sources = answer_question(request.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Chat failed while generating an answer.") from exc

    return ChatResponse(answer=answer, sources=sources)


def _unique_destination(path: Path) -> Path:
    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix
    for index in range(1, 1000):
        candidate = path.with_name(f"{stem}_{index}{suffix}")
        if not candidate.exists():
            return candidate

    raise RuntimeError("Could not create a unique file name for the upload.")
