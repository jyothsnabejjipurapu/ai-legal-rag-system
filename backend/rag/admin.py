from django.contrib import admin
from .models import QueryHistory


@admin.register(QueryHistory)
class QueryHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'query_text', 'created_at']
    list_filter = ['created_at']
    search_fields = ['query_text', 'user__username']
    readonly_fields = ['created_at']

