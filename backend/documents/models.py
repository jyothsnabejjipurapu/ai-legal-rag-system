from django.db import models
from django.conf import settings
import os


class Document(models.Model):
    """Legal document model."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=500)
    original_pdf = models.FileField(upload_to='documents/pdfs/')
    extracted_text = models.TextField(blank=True)
    file_size = models.BigIntegerField(help_text="File size in bytes")
    page_count = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_processed = models.BooleanField(default=False, help_text="Whether embeddings are generated")
    
    class Meta:
        db_table = 'documents'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.title
    
    @property
    def original_pdf_url(self):
        if self.original_pdf:
            return self.original_pdf.url
        return None


class Chunk(models.Model):
    """Text chunk from a document for vector search."""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    chunk_text = models.TextField()
    chunk_index = models.IntegerField(help_text="Order of chunk in document")
    start_char = models.IntegerField(help_text="Starting character position in original text")
    end_char = models.IntegerField(help_text="Ending character position in original text")
    embedding_vector_id = models.CharField(max_length=255, blank=True, help_text="Vector DB ID")
    page_number = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'chunks'
        ordering = ['document', 'chunk_index']
        unique_together = ['document', 'chunk_index']
    
    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.title}"

