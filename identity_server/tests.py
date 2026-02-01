import pytest
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from blockchain.models import Authority

@pytest.mark.django_db
class IdentityServerTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.authority = Authority.objects.create(user=self.user, validator_type='government', stake=1000)
        self.client.login(username='testuser', password='password')

    def test_verify_identity(self):
        data = {"user_id": 1}
        response = self.client.post('/identity/verify/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
