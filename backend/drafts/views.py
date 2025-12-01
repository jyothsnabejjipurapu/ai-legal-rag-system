from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Draft
from .serializers import DraftSerializer, DraftCreateSerializer, SummarizeSerializer
from .services import generate_draft, summarize_document
from documents.models import Document


class DraftViewSet(viewsets.ModelViewSet):
    """ViewSet for legal drafts."""
    serializer_class = DraftSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Draft.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Create a new legal draft."""
        serializer = DraftCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        draft_type = serializer.validated_data['draft_type']
        context = serializer.validated_data['context']
        tone = serializer.validated_data.get('tone', 'FORMAL')
        language = serializer.validated_data.get('language', 'English')
        title = serializer.validated_data.get('title', f"{draft_type} Draft")
        related_doc_ids = serializer.validated_data.get('related_document_ids', [])
        additional_instructions = serializer.validated_data.get('additional_instructions', '')
        
        # Get related documents
        related_docs = []
        if related_doc_ids:
            related_docs = Document.objects.filter(
                id__in=related_doc_ids,
                user=request.user
            )
            related_docs_data = [
                {
                    'title': doc.title,
                    'summary': doc.extracted_text[:500] if doc.extracted_text else '',
                }
                for doc in related_docs
            ]
        else:
            related_docs_data = []
        
        # Generate draft
        try:
            result = generate_draft(
                draft_type=draft_type,
                context=context,
                tone=tone,
                language=language,
                related_documents=related_docs_data,
                additional_instructions=additional_instructions
            )
        except Exception as e:
            return Response(
                {'error': f'Failed to generate draft: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Create draft record
        draft = Draft.objects.create(
            user=request.user,
            draft_type=draft_type,
            title=title,
            content=result['content'],
            context=context,
            tone=tone,
            language=language,
            citations=result.get('citations', []),
        )
        
        if related_docs:
            draft.related_documents.set(related_docs)
        
        serializer = DraftSerializer(draft, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def summarize(self, request):
        """Generate document summary."""
        serializer = SummarizeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        document_id = serializer.validated_data['document_id']
        summary_type = serializer.validated_data.get('summary_type', 'COMPREHENSIVE')
        
        # Get document
        document = get_object_or_404(Document, id=document_id, user=request.user)
        
        if not document.extracted_text:
            return Response(
                {'error': 'Document text not available'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generate summary
        try:
            result = summarize_document(document.extracted_text, summary_type)
        except Exception as e:
            return Response(
                {'error': f'Failed to generate summary: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Optionally save as draft
        if request.data.get('save_as_draft', False):
            draft = Draft.objects.create(
                user=request.user,
                draft_type='SUMMARY',
                title=f"Summary: {document.title}",
                content=result['summary'],
                context=f"Summary of document: {document.title}",
            )
            draft.related_documents.add(document)
            
            return Response({
                'summary': result['summary'],
                'summary_type': summary_type,
                'draft_id': draft.id,
            })
        
        return Response(result)

