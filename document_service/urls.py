from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.UploadDocumentView.as_view(), name='upload_document'),
]