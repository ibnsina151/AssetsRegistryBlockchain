from django.urls import path
from . import views

urlpatterns = [
    path('verify/', views.VerifyIdentityView.as_view(), name='verify_identity'),
]