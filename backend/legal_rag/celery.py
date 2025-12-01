"""
Celery configuration for legal_rag project.
"""
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'legal_rag.settings')

app = Celery('legal_rag')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

