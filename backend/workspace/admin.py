from django.contrib import admin
from .models import Bookmark, Highlight, SavedSearch


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'document', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'document__title']


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = ['user', 'document', 'color', 'created_at']
    list_filter = ['color', 'created_at']
    search_fields = ['user__username', 'document__title']


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title', 'query_text', 'user__username']

