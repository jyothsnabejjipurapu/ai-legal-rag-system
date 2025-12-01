from django.contrib import admin
from .models import Draft


@admin.register(Draft)
class DraftAdmin(admin.ModelAdmin):
    list_display = ['title', 'draft_type', 'user', 'tone', 'created_at']
    list_filter = ['draft_type', 'tone', 'created_at']
    search_fields = ['title', 'content', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['related_documents']

