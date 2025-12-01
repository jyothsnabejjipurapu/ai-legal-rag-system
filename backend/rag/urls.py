from django.urls import path
from .views import rag_query, query_history, similar_cases

urlpatterns = [
    path('query/', rag_query, name='rag_query'),
    path('history/', query_history, name='query_history'),
    path('similar-cases/', similar_cases, name='similar_cases'),
]

