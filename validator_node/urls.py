from django.urls import path
from . import views

urlpatterns = [
    path('validate/', views.ValidateBlockView.as_view(), name='validate_block'),
]