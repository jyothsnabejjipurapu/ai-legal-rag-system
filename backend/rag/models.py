from django.db import models
from django.conf import settings
import json


class QueryHistory(models.Model):
    """Store user query history for RAG searches."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='queries')
    query_text = models.TextField()
    response_text = models.TextField()
    citations = models.JSONField(default=list, help_text="List of chunk IDs and document references")
    retrieved_chunks = models.JSONField(default=list, help_text="Retrieved chunk metadata")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'query_history'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Query by {self.user.username} at {self.created_at}"

