from rest_framework import serializers
from .models import QueryHistory
from documents.serializers import DocumentSerializer


class QueryHistorySerializer(serializers.ModelSerializer):
    """Serializer for query history."""
    class Meta:
        model = QueryHistory
        fields = ['id', 'query_text', 'response_text', 'citations', 'retrieved_chunks', 'created_at']
        read_only_fields = ['id', 'created_at']


class RAGQuerySerializer(serializers.Serializer):
    """Serializer for RAG query requests."""
    query = serializers.CharField(required=True, help_text="Legal question to search")
    top_k = serializers.IntegerField(default=5, min_value=1, max_value=20)
    document_id = serializers.IntegerField(required=False, help_text="Filter by specific document")

