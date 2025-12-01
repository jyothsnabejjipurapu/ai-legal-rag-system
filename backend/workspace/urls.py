from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookmarkViewSet, HighlightViewSet, SavedSearchViewSet, WorkspaceViewSet

router = DefaultRouter()
router.register(r'bookmarks', BookmarkViewSet, basename='bookmark')
router.register(r'highlights', HighlightViewSet, basename='highlight')
router.register(r'saved-searches', SavedSearchViewSet, basename='saved-search')
router.register(r'workspace', WorkspaceViewSet, basename='workspace')

urlpatterns = [
    path('', include(router.urls)),
]

