from uuid import UUID

from app.features.vector_store.chroma import collection


def add_document_chunks(
    document_id: UUID,
    subject_id: UUID,
    chunks: list[str]
):
    ids = [
        f"{document_id}_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": str(document_id),
            "subject_id": str(subject_id),
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    return {
        "document_id": str(document_id),
        "chunks_added": len(chunks)
    }


def search_documents(
    query: str,
    subject_id: UUID | None = None,
    document_id: UUID | None = None,
    n_results: int = 5
):
    where = None

    if document_id:
        where = {
            "document_id": str(document_id)
        }

    elif subject_id:
        where = {
            "subject_id": str(subject_id)
        }

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where
    )

    return results



def search_document_chunks(
    query: str,
    subject_id=None,
    document_id=None,
    n_results: int = 5
):
    results = search_documents(
        query=query,
        subject_id=subject_id,
        document_id=document_id,
        n_results=n_results
    )

    documents = results.get("documents", [[]])

    if not documents:
        return []

    return documents[0]