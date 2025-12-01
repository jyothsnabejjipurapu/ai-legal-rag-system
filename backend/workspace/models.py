from django.db import models
from django.conf import settings


class Bookmark(models.Model):
    """User bookmarks for documents and chunks."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE, related_name='bookmarks')
    chunk = models.ForeignKey('documents.Chunk', on_delete=models.CASCADE, null=True, blank=True, related_name='bookmarks')
    note_text = models.TextField(blank=True, help_text="User's note about this bookmark")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'bookmarks'
        ordering = ['-created_at']
        unique_together = ['user', 'document', 'chunk']
    
    def __str__(self):
        return f"Bookmark by {self.user.username} - {self.document.title}"


class Highlight(models.Model):
    """Text highlights in documents."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='highlights')
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE, related_name='highlights')
    chunk = models.ForeignKey('documents.Chunk', on_delete=models.CASCADE, related_name='highlights')
    highlighted_text = models.TextField()
    start_char = models.IntegerField()
    end_char = models.IntegerField()
    color = models.CharField(max_length=20, default='yellow')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'highlights'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Highlight in {self.document.title}"


class SavedSearch(models.Model):
    """Saved search queries for quick access."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_searches')
    query_text = models.TextField()
    title = models.CharField(max_length=255)
    filters = models.JSONField(default=dict, help_text="Search filters (document_id, date_range, etc.)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'saved_searches'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"

