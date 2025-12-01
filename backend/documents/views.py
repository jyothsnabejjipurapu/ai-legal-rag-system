from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
import tempfile
import logging

from .models import Document, Chunk
from .serializers import DocumentSerializer, DocumentUploadSerializer, ChunkSerializer
from .services import extract_text_from_pdf, chunk_text
from rag.tasks import process_document_embeddings

logger = logging.getLogger(__name__)


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for document management."""
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            return Document.objects.filter(user=self.request.user)
        except Exception as e:
            logger.error(f"Error fetching documents: {str(e)}", exc_info=True)
            return Document.objects.none()
    
    def list(self, request, *args, **kwargs):
        """List documents with error handling."""
        try:
            return super().list(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error listing documents: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to list documents: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def create(self, request, *args, **kwargs):
        """Upload and process a document."""
        serializer = DocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        uploaded_file = serializer.validated_data['file']
        title = serializer.validated_data.get('title') or uploaded_file.name
        
        # Save file
        file_path = default_storage.save(
            f'documents/pdfs/{uploaded_file.name}',
            ContentFile(uploaded_file.read())
        )
        
        # Extract text
        try:
            # Try to get local path (works with local storage)
            try:
                full_path = default_storage.path(file_path)
            except NotImplementedError:
                # If using cloud storage, read file content directly
                with default_storage.open(file_path, 'rb') as f:
                    # Save to temp file for PDF processing
                    import tempfile
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(f.read())
                        full_path = tmp_file.name
            
            extracted_text, page_count = extract_text_from_pdf(full_path)
        except Exception as e:
            default_storage.delete(file_path)
            return Response(
                {'error': f'Failed to extract text from PDF: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create document record
        document = Document.objects.create(
            user=request.user,
            title=title,
            original_pdf=file_path,
            extracted_text=extracted_text,
            file_size=uploaded_file.size,
            page_count=page_count,
        )
        
        # Chunk the text
        try:
            chunks_data = chunk_text(extracted_text)
            chunk_index = 0
            for chunk_text_content, start_char, end_char in chunks_data:
                Chunk.objects.create(
                    document=document,
                    chunk_text=chunk_text_content,
                    chunk_index=chunk_index,
                    start_char=start_char,
                    end_char=end_char,
                )
                chunk_index += 1
        except Exception as e:
            logger.error(f"Error chunking document: {str(e)}", exc_info=True)
            # Continue even if chunking fails - document is still created
        
        # Process embeddings asynchronously
        try:
            process_document_embeddings.delay(document.id)
        except Exception as e:
            logger.error(f"Error queuing embedding task: {str(e)}", exc_info=True)
            # Continue - embeddings can be processed later
        
        serializer = DocumentSerializer(document, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def chunks(self, request, pk=None):
        """Get chunks for a document."""
        document = self.get_object()
        chunks = document.chunks.all()
        serializer = ChunkSerializer(chunks, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reprocess(self, request, pk=None):
        """Reprocess document embeddings."""
        document = self.get_object()
        process_document_embeddings.delay(document.id)
        return Response({'message': 'Document reprocessing started'})

