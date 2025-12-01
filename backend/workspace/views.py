from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
import logging

from .models import Bookmark, Highlight, SavedSearch
from .serializers import BookmarkSerializer, HighlightSerializer, SavedSearchSerializer
from documents.models import Document, Chunk
from drafts.models import Draft
from rag.models import QueryHistory
from drafts.serializers import DraftSerializer
from rag.serializers import QueryHistorySerializer

logger = logging.getLogger(__name__)


class BookmarkViewSet(viewsets.ModelViewSet):
    """ViewSet for bookmarks."""
    serializer_class = BookmarkSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Bookmark.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Create a bookmark."""
        document_id = request.data.get('document_id')
        chunk_id = request.data.get('chunk_id')
        note_text = request.data.get('note_text', '')
        
        if not document_id:
            return Response(
                {'error': 'document_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        document = get_object_or_404(Document, id=document_id, user=request.user)
        chunk = None
        
        if chunk_id:
            chunk = get_object_or_404(Chunk, id=chunk_id, document=document)
        
        bookmark, created = Bookmark.objects.get_or_create(
            user=request.user,
            document=document,
            chunk=chunk,
            defaults={'note_text': note_text}
        )
        
        if not created:
            bookmark.note_text = note_text
            bookmark.save()
        
        serializer = self.get_serializer(bookmark)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class HighlightViewSet(viewsets.ModelViewSet):
    """ViewSet for highlights."""
    serializer_class = HighlightSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Highlight.objects.filter(user=self.request.user)


class SavedSearchViewSet(viewsets.ModelViewSet):
    """ViewSet for saved searches."""
    serializer_class = SavedSearchSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)


class WorkspaceViewSet(viewsets.ViewSet):
    """Workspace dashboard data."""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get workspace dashboard data."""
        try:
            user = request.user
            
            # Get recent items
            recent_documents = Document.objects.filter(user=user)[:5]
            recent_drafts = Draft.objects.filter(user=user)[:5]
            recent_queries = QueryHistory.objects.filter(user=user)[:5]
            recent_bookmarks = Bookmark.objects.filter(user=user)[:5]
            
            from documents.serializers import DocumentSerializer
            from rag.serializers import QueryHistorySerializer
            from .serializers import BookmarkSerializer
            
            return Response({
                'recent_documents': DocumentSerializer(recent_documents, many=True, context={'request': request}).data,
                'recent_drafts': DraftSerializer(recent_drafts, many=True, context={'request': request}).data,
                'recent_queries': QueryHistorySerializer(recent_queries, many=True).data,
                'recent_bookmarks': BookmarkSerializer(recent_bookmarks, many=True, context={'request': request}).data,
                'stats': {
                    'total_documents': Document.objects.filter(user=user).count(),
                    'total_drafts': Draft.objects.filter(user=user).count(),
                    'total_queries': QueryHistory.objects.filter(user=user).count(),
                    'total_bookmarks': Bookmark.objects.filter(user=user).count(),
                }
            })
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in dashboard: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to load dashboard: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def my_drafts(self, request):
        """Get user's drafts."""
        try:
            drafts = Draft.objects.filter(user=request.user)
            serializer = DraftSerializer(drafts, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error in my_drafts: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to load drafts: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def my_queries(self, request):
        """Get user's query history."""
        try:
            queries = QueryHistory.objects.filter(user=request.user)
            serializer = QueryHistorySerializer(queries, many=True)
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error in my_queries: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to load queries: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def my_bookmarks(self, request):
        """Get user's bookmarks."""
        try:
            bookmarks = Bookmark.objects.filter(user=request.user)
            serializer = BookmarkSerializer(bookmarks, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error in my_bookmarks: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to load bookmarks: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

