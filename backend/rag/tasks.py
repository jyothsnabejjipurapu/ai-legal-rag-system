"""
Celery tasks for async RAG processing.
"""
from celery import shared_task
from django.conf import settings
from documents.models import Document, Chunk
from .services import store_chunk_embedding, ensure_collection_exists


@shared_task
def process_document_embeddings(document_id: int):
    """Process document chunks and generate embeddings."""
    try:
        document = Document.objects.get(id=document_id)
        ensure_collection_exists()
        
        chunks = document.chunks.all()
        for chunk in chunks:
            if not chunk.embedding_vector_id:
                # Generate and store embedding
                vector_id = store_chunk_embedding(
                    chunk_id=chunk.id,
                    chunk_text=chunk.chunk_text,
                    document_id=document.id,
                    chunk_index=chunk.chunk_index,
                    metadata={
                        "title": document.title,
                        "page_number": chunk.page_number,
                    }
                )
                chunk.embedding_vector_id = vector_id
                chunk.save()
        
        document.is_processed = True
        document.save()
        
        return f"Processed {chunks.count()} chunks for document {document_id}"
    except Exception as e:
        return f"Error processing document {document_id}: {str(e)}"

