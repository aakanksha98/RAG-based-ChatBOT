from uuid import uuid4

import chromadb

from app.chunking import TextChunk
from app.config import settings


def get_collection():
    try:
        settings.chroma_path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(settings.chroma_path))
        return client.get_or_create_collection(name=settings.chroma_collection)
    except Exception as exc:
        raise RuntimeError("Vector database is unavailable.") from exc


def index_chunks(chunks: list[TextChunk], embeddings: list[list[float]]) -> int:
    if len(chunks) != len(embeddings):
        raise RuntimeError("Chunk and embedding counts do not match.")

    if not chunks:
        return 0

    try:
        collection = get_collection()
        batch_id = uuid4().hex
        ids = [f"{batch_id}-{chunk.chunk_index}" for chunk in chunks]
        metadatas = [
            {
                "file_name": chunk.file_name,
                "page": chunk.page or 0,
                "chunk_index": chunk.chunk_index,
            }
            for chunk in chunks
        ]

        collection.add(
            ids=ids,
            documents=[chunk.text for chunk in chunks],
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(chunks)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError("Vector database indexing failed.") from exc


def query_chunks(question_embedding: list[float], top_k: int = 4) -> list[dict]:
    try:
        collection = get_collection()
        result = collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError("Vector database query failed.") from exc

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    matches: list[dict] = []
    for document, metadata, distance in zip(documents, metadatas, distances):
        matches.append(
            {
                "text": document,
                "file_name": metadata.get("file_name", "Unknown"),
                "page": metadata.get("page") or None,
                "distance": distance,
            }
        )
    return matches
