"""
Django signals for RAG operations.
"""
from django.db.models.signals import post_delete
from django.dispatch import receiver
from documents.models import Chunk
from .services import delete_chunk_embedding


@receiver(post_delete, sender=Chunk)
def delete_chunk_vector(sender, instance, **kwargs):
    """Delete chunk embedding when chunk is deleted."""
    if instance.embedding_vector_id:
        delete_chunk_embedding(instance.embedding_vector_id)

