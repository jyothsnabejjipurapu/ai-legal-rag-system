"""
RAG services: Embeddings, Vector Search, LLM Integration
"""
import os
from typing import List, Dict, Tuple
from django.conf import settings
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import openai
import uuid


# Initialize embedding model
_embedding_model = None

def get_embedding_model():
    """Lazy load embedding model."""
    global _embedding_model
    if _embedding_model is None:
        model_name = settings.EMBEDDING_MODEL
        _embedding_model = SentenceTransformer(model_name)
    return _embedding_model


# Initialize Qdrant client
_qdrant_client = None

def get_qdrant_client():
    """Initialize and return Qdrant client."""
    global _qdrant_client
    if _qdrant_client is None:
        url = settings.QDRANT_URL
        api_key = settings.QDRANT_API_KEY if hasattr(settings, 'QDRANT_API_KEY') and settings.QDRANT_API_KEY else None
        _qdrant_client = QdrantClient(url=url, api_key=api_key)
    return _qdrant_client


# Initialize OpenAI client
def get_openai_client():
    """Initialize OpenAI client."""
    openai.api_key = settings.OPENAI_API_KEY
    return openai


def ensure_collection_exists(collection_name: str = "legal_documents"):
    """Ensure Qdrant collection exists."""
    client = get_qdrant_client()
    model = get_embedding_model()
    embedding_dim = model.get_sentence_embedding_dimension()
    
    try:
        client.get_collection(collection_name)
    except Exception:
        # Collection doesn't exist, create it
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=embedding_dim,
                distance=Distance.COSINE
            )
        )


def generate_embedding(text: str) -> List[float]:
    """Generate embedding for text."""
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def store_chunk_embedding(chunk_id: int, chunk_text: str, document_id: int, chunk_index: int, metadata: dict = None):
    """Store chunk embedding in vector database."""
    ensure_collection_exists()
    client = get_qdrant_client()
    
    embedding = generate_embedding(chunk_text)
    point_id = str(uuid.uuid4())
    
    payload = {
        "chunk_id": chunk_id,
        "document_id": document_id,
        "chunk_index": chunk_index,
        "text": chunk_text[:500],  # Store first 500 chars for preview
    }
    if metadata:
        payload.update(metadata)
    
    client.upsert(
        collection_name="legal_documents",
        points=[PointStruct(
            id=point_id,
            vector=embedding,
            payload=payload
        )]
    )
    
    return point_id


def search_similar_chunks(query_text: str, top_k: int = 5, document_filter: int = None) -> List[Dict]:
    """Search for similar chunks using vector similarity."""
    ensure_collection_exists()
    client = get_qdrant_client()
    
    query_embedding = generate_embedding(query_text)
    
    # Build filter if document_id is specified
    filter_dict = None
    if document_filter:
        filter_dict = {
            "must": [{
                "key": "document_id",
                "match": {"value": document_filter}
            }]
        }
    
    results = client.search(
        collection_name="legal_documents",
        query_vector=query_embedding,
        limit=top_k,
        query_filter=filter_dict
    )
    
    return [
        {
            "chunk_id": result.payload.get("chunk_id"),
            "document_id": result.payload.get("document_id"),
            "chunk_index": result.payload.get("chunk_index"),
            "text": result.payload.get("text", ""),
            "score": result.score,
            "vector_id": str(result.id),
        }
        for result in results
    ]


def generate_rag_response(query: str, retrieved_chunks: List[Dict], context: str = None) -> Tuple[str, List[Dict]]:
    """Generate RAG response using OpenAI LLM."""
    client = get_openai_client()
    
    # Build context from retrieved chunks
    context_text = "\n\n".join([
        f"[Document {chunk['document_id']}, Chunk {chunk['chunk_index']}]:\n{chunk['text']}"
        for chunk in retrieved_chunks
    ])
    
    # Build prompt
    system_prompt = """You are an expert legal research assistant specializing in Indian law. 
    Your task is to answer legal questions based on the provided context from legal documents.
    Always cite the specific document and chunk numbers in your response.
    Be precise, accurate, and reference relevant sections, acts, and legal principles."""
    
    user_prompt = f"""Context from legal documents:
{context_text}

Question: {query}

Please provide a comprehensive answer based on the context above. Include citations to the specific documents and chunks you reference."""

    try:
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=1500
        )
        
        answer = response.choices[0].message.content
        
        # Build citations
        citations = [
            {
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "chunk_index": chunk["chunk_index"],
                "relevance_score": chunk["score"],
            }
            for chunk in retrieved_chunks
        ]
        
        return answer, citations
        
    except Exception as e:
        raise Exception(f"Failed to generate RAG response: {str(e)}")


def delete_chunk_embedding(vector_id: str):
    """Delete chunk embedding from vector database."""
    client = get_qdrant_client()
    try:
        client.delete(
            collection_name="legal_documents",
            points_selector=[vector_id]
        )
    except Exception as e:
        print(f"Error deleting vector: {str(e)}")

