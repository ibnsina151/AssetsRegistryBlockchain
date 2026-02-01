import pytest
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from document_service.models import Document

@pytest.mark.django_db
class DocumentServiceTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')

    def test_upload_document(self):
        data = {"title": "Test Doc", "doc_type": "passport"}
        response = self.client.post('/documents/upload/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Document.objects.count(), 1)
