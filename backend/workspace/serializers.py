from rest_framework import serializers
from .models import Bookmark, Highlight, SavedSearch
from documents.serializers import DocumentSerializer, ChunkSerializer


class BookmarkSerializer(serializers.ModelSerializer):
    """Serializer for bookmarks."""
    document_data = DocumentSerializer(source='document', read_only=True, allow_null=True)
    chunk_data = serializers.SerializerMethodField()
    
    class Meta:
        model = Bookmark
        fields = ['id', 'document', 'document_data', 'chunk', 'chunk_data', 'note_text', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_chunk_data(self, obj):
        """Safely get chunk data."""
        if obj.chunk:
            return ChunkSerializer(obj.chunk).data
        return None


class HighlightSerializer(serializers.ModelSerializer):
    """Serializer for highlights."""
    document_data = DocumentSerializer(source='document', read_only=True, allow_null=True)
    chunk_data = serializers.SerializerMethodField()
    
    class Meta:
        model = Highlight
        fields = [
            'id', 'document', 'document_data', 'chunk', 'chunk_data',
            'highlighted_text', 'start_char', 'end_char', 'color', 'note', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_chunk_data(self, obj):
        """Safely get chunk data."""
        if obj.chunk:
            return ChunkSerializer(obj.chunk).data
        return None


class SavedSearchSerializer(serializers.ModelSerializer):
    """Serializer for saved searches."""
    class Meta:
        model = SavedSearch
        fields = ['id', 'query_text', 'title', 'filters', 'created_at']
        read_only_fields = ['id', 'created_at']

