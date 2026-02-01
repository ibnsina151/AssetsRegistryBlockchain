import pytest
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from blockchain.models import Block, Authority

@pytest.mark.django_db
class ValidatorNodeTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.authority = Authority.objects.create(user=self.user, validator_type='government', stake=1000)
        self.client.login(username='testuser', password='password')

    def test_validate_block(self):
        block = Block.objects.create(index=1, previous_hash='0'*64)
        data = {"block_id": block.id}
        response = self.client.post('/validator/validate/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('is_valid', response.data)
