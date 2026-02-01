from django.urls import path
from . import views

urlpatterns = [
    path('status/', views.GatewayStatusView.as_view(), name='gateway_status'),
]