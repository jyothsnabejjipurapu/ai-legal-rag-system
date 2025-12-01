from django.urls import path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db.models import Count
from documents.models import Document, Chunk
from rag.models import QueryHistory
from workspace.models import Bookmark
from qdrant_client import QdrantClient
from django.conf import settings


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_stats(request):
    """Get admin statistics."""
    stats = {
        'total_documents': Document.objects.count(),
        'total_chunks': Chunk.objects.count(),
        'total_queries': QueryHistory.objects.count(),
        'total_bookmarks': Bookmark.objects.count(),
        'processed_documents': Document.objects.filter(is_processed=True).count(),
        'users_by_role': list(
            Document.objects.values('user__role')
            .annotate(count=Count('user'))
        ),
    }
    return Response(stats)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def vector_stats(request):
    """Get vector database statistics."""
    try:
        from qdrant_client import QdrantClient
        client = QdrantClient(url=settings.QDRANT_URL, api_key=getattr(settings, 'QDRANT_API_KEY', None))
        collection_info = client.get_collection("legal_documents")
        
        return Response({
            'collection_name': 'legal_documents',
            'points_count': collection_info.points_count,
            'vectors_count': collection_info.vectors_count,
            'indexed_vectors_count': collection_info.indexed_vectors_count,
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([IsAdminUser])
def reindex(request):
    """Trigger reindexing of all documents."""
    from rag.tasks import process_document_embeddings
    from documents.models import Document
    
    document_ids = request.data.get('document_ids', [])
    
    if document_ids:
        documents = Document.objects.filter(id__in=document_ids)
    else:
        documents = Document.objects.all()
    
    task_ids = []
    for doc in documents:
        doc.is_processed = False
        doc.save()
        task = process_document_embeddings.delay(doc.id)
        task_ids.append(task.id)
    
    return Response({
        'message': f'Reindexing started for {len(task_ids)} documents',
        'task_ids': task_ids
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_logs(request):
    """Get system logs (basic implementation)."""
    # In production, integrate with proper logging system
    return Response({
        'message': 'Log viewing not implemented. Integrate with logging service.',
        'logs': []
    })


urlpatterns = [
    path('stats/', admin_stats, name='admin_stats'),
    path('vector-stats/', vector_stats, name='vector_stats'),
    path('reindex/', reindex, name='reindex'),
    path('logs/', admin_logs, name='admin_logs'),
]

