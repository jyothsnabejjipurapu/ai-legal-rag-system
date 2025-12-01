from rest_framework import serializers
from .models import Document, Chunk


class ChunkSerializer(serializers.ModelSerializer):
    """Serializer for document chunks."""
    class Meta:
        model = Chunk
        fields = ['id', 'chunk_text', 'chunk_index', 'start_char', 'end_char', 'page_number']
        read_only_fields = ['id']


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer for documents."""
    chunks_count = serializers.SerializerMethodField()
    original_pdf_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = [
            'id', 'title', 'original_pdf', 'original_pdf_url', 'extracted_text',
            'file_size', 'page_count', 'uploaded_at', 'updated_at',
            'is_processed', 'chunks_count'
        ]
        read_only_fields = ['id', 'uploaded_at', 'updated_at', 'is_processed', 'chunks_count']
    
    def get_chunks_count(self, obj):
        """Safely get chunks count."""
        try:
            return obj.chunks.count()
        except Exception:
            return 0
    
    def get_original_pdf_url(self, obj):
        """Safely get PDF URL."""
        try:
            request = self.context.get('request')
            if obj.original_pdf and request:
                return request.build_absolute_uri(obj.original_pdf.url)
        except Exception:
            pass
        return None


class DocumentUploadSerializer(serializers.Serializer):
    """Serializer for document upload."""
    file = serializers.FileField()
    title = serializers.CharField(max_length=500, required=False)

