import chromadb
from sentence_transformers import SentenceTransformer

client = chromadb.PersistentClient(path="vector_db")

collection = client.get_or_create_collection(
    name="plant_document")

model = SentenceTransformer("all-MiniLM-L6-v2")
def split_text(text, chunk_size=700):

    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])

    return chunks


def build_index(text, file_name):

    chunks = split_text(text)

    embeddings = model.encode(chunks).tolist()

    ids = []
    metadatas = []

    start = collection.count()

    for i, chunk in enumerate(chunks):

        ids.append(str(start + i))

        metadatas.append({
            "source": file_name,
            "chunk": i + 1
        })

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(file_name, "added successfully")


def search(query):

    query_embedding = model.encode([query]).tolist()[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=20,
        include=["documents","metadatas","distances"]
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    context = ""
    source = ""

    used_files = set()

    for doc, meta, distance in zip(documents, metadatas, distances):

        # Irrelevant chunks skip karo
        if distance > 1.2:
            continue

        if meta:
            file_name = meta.get("source", "Unknown")
            chunk = meta.get("chunk", "-")
        else:
            file_name = "Unknown"
            chunk = "-"

        context += f"""

Document : {file_name}
Chunk : {chunk}

{doc}

------------------------------------

"""

        if file_name not in used_files:
            source += f"📄 {file_name}\n"
            used_files.add(file_name)

    return context, source

def delete_document_vectors(file_name):

    results = collection.get(
        where={"source": file_name}
    )

    if results["ids"]:

        collection.delete(
            ids=results["ids"]
        )

    print(file_name, "deleted from ChromaDB")