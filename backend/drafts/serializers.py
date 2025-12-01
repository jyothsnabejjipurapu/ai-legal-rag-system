from rest_framework import serializers
from .models import Draft
from documents.serializers import DocumentSerializer


class DraftSerializer(serializers.ModelSerializer):
    """Serializer for legal drafts."""
    related_documents_data = DocumentSerializer(source='related_documents', many=True, read_only=True)
    
    class Meta:
        model = Draft
        fields = [
            'id', 'draft_type', 'title', 'content', 'context', 'tone',
            'language', 'related_documents', 'related_documents_data',
            'citations', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DraftCreateSerializer(serializers.Serializer):
    """Serializer for creating drafts."""
    draft_type = serializers.ChoiceField(choices=Draft.DRAFT_TYPE_CHOICES)
    context = serializers.CharField(required=True, help_text="Context/situation for the draft")
    tone = serializers.ChoiceField(choices=Draft.TONE_CHOICES, default='FORMAL', required=False)
    language = serializers.CharField(default='English', required=False)
    title = serializers.CharField(max_length=500, required=False)
    related_document_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text="List of document IDs to use as context"
    )
    additional_instructions = serializers.CharField(required=False, allow_blank=True)


class SummarizeSerializer(serializers.Serializer):
    """Serializer for document summarization."""
    document_id = serializers.IntegerField(required=True)
    summary_type = serializers.ChoiceField(
        choices=[
            ('ISSUE_WISE', 'Issue-wise'),
            ('ACT_WISE', 'Act-wise'),
            ('ARGUMENT_WISE', 'Argument-wise'),
            ('JUDGMENT_WISE', 'Judgment-wise'),
            ('COMPREHENSIVE', 'Comprehensive'),
        ],
        default='COMPREHENSIVE',
        required=False
    )

