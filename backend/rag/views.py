from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q

from .models import QueryHistory
from .serializers import RAGQuerySerializer, QueryHistorySerializer
from .services import search_similar_chunks, generate_rag_response
from documents.models import Document, Chunk


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rag_query(request):
    """RAG search endpoint."""
    serializer = RAGQuerySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    query = serializer.validated_data['query']
    top_k = serializer.validated_data.get('top_k', 5)
    document_id = serializer.validated_data.get('document_id')
    
    # If document_id is provided, verify user has access
    if document_id:
        try:
            document = Document.objects.get(id=document_id, user=request.user)
        except Document.DoesNotExist:
            return Response(
                {'error': 'Document not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    # Search for similar chunks
    try:
        retrieved_chunks = search_similar_chunks(query, top_k=top_k, document_filter=document_id)
    except Exception as e:
        return Response(
            {'error': f'Vector search failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    if not retrieved_chunks:
        return Response({
            'answer': 'No relevant documents found in the knowledge base.',
            'citations': [],
            'retrieved_chunks': []
        })
    
    # Get full chunk texts from database
    chunk_ids = [chunk['chunk_id'] for chunk in retrieved_chunks if chunk.get('chunk_id')]
    chunks = Chunk.objects.filter(id__in=chunk_ids).select_related('document')
    
    # Enhance retrieved chunks with full text
    chunk_map = {chunk.id: chunk for chunk in chunks}
    enhanced_chunks = []
    for ret_chunk in retrieved_chunks:
        if ret_chunk.get('chunk_id') and ret_chunk['chunk_id'] in chunk_map:
            db_chunk = chunk_map[ret_chunk['chunk_id']]
            enhanced_chunk = {
                **ret_chunk,
                'full_text': db_chunk.chunk_text,
                'document_title': db_chunk.document.title,
                'document_id': db_chunk.document.id,
            }
            enhanced_chunks.append(enhanced_chunk)
    
    # Generate RAG response
    try:
        answer, citations = generate_rag_response(query, enhanced_chunks)
    except Exception as e:
        return Response(
            {'error': f'Failed to generate answer: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    # Save query history
    query_history = QueryHistory.objects.create(
        user=request.user,
        query_text=query,
        response_text=answer,
        citations=citations,
        retrieved_chunks=enhanced_chunks,
    )
    
    return Response({
        'answer': answer,
        'citations': citations,
        'retrieved_chunks': enhanced_chunks,
        'query_id': query_history.id,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def query_history(request):
    """Get user's query history."""
    queries = QueryHistory.objects.filter(user=request.user)
    serializer = QueryHistorySerializer(queries, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def similar_cases(request):
    """Find similar cases based on query."""
    query = request.GET.get('query', '')
    top_k = int(request.GET.get('top_k', 5))
    
    if not query:
        return Response({'error': 'Query parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Search for similar chunks
    retrieved_chunks = search_similar_chunks(query, top_k=top_k)
    
    # Get unique documents
    document_ids = list(set([chunk['document_id'] for chunk in retrieved_chunks if chunk.get('document_id')]))
    documents = Document.objects.filter(id__in=document_ids, user=request.user)
    
    from documents.serializers import DocumentSerializer
    serializer = DocumentSerializer(documents, many=True, context={'request': request})
    
    return Response({
        'similar_documents': serializer.data,
        'retrieved_chunks': retrieved_chunks,
    })

