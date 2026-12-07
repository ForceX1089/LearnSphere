import chromadb
from pathlib import Path


CHROMA_DIR = Path("storage/chroma")


client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)


collection = client.get_or_create_collection(
    name="learnsphere_documents"
)