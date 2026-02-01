import pytest
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Asset, Transaction, Block, Authority
from .utils import generate_key_pair

@pytest.mark.django_db
class AssetAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        private, public = generate_key_pair()
        self.authority = Authority.objects.create(user=self.user, validator_type='government', stake=1000, public_key=public, private_key=private)
        self.client.login(username='testuser', password='password')
        # Create genesis block if not exists
        if not Block.objects.exists():
            Block.objects.create(index=0, previous_hash='0'*64)

    def test_create_asset(self):
        data = {
            "asset_type": "car",
            "description": "Test Car",
            "identifier": "VIN123"
        }
        response = self.client.post('/api/api/assets/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Asset.objects.count(), 1)

    def test_list_assets(self):
        Asset.objects.create(asset_type='house', description='Test House', identifier='ADDR123', current_owner=self.user)
        response = self.client.get('/api/assets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


@pytest.mark.django_db
class TransactionAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        private, public = generate_key_pair()
        self.authority = Authority.objects.create(user=self.user, validator_type='government', stake=1000, public_key=public, private_key=private)
        self.asset = Asset.objects.create(asset_type='car', description='Test', identifier='VIN', current_owner=self.user)
        self.client.login(username='testuser', password='password')
        # Create genesis block if not exists
        if not Block.objects.exists():
            Block.objects.create(index=0, previous_hash='0'*64)

    def test_create_transaction(self):
        new_user = User.objects.create_user(username='newuser', password='password')
        data = {"asset": self.asset.id, "new_owner": new_user.id}
        response = self.client.post('/api/transactions/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.count(), 1)


@pytest.mark.django_db
class BlockAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        private, public = generate_key_pair()
        self.authority = Authority.objects.create(user=self.user, validator_type='government', stake=1000, public_key=public, private_key=private)
        self.asset = Asset.objects.create(asset_type='car', description='Test', identifier='VIN', current_owner=self.user)
        self.client.login(username='testuser', password='password')
        # Create genesis block if not exists
        if not Block.objects.exists():
            Block.objects.create(index=0, previous_hash='0'*64)

    def test_propose_block(self):
        # Create a pending transaction
        new_user = User.objects.create_user(username='newuser', password='password')
        Transaction.objects.create(asset=self.asset, previous_owner=self.user, new_owner=new_user, signature='mocksig')
        response = self.client.post('/api/blocks/propose/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Block.objects.count(), 2)  # Genesis + new

    def test_sign_block(self):
        block = Block.objects.create(index=1, previous_hash='0'*64)
        data = {"block_id": block.id}
        response = self.client.post('/api/blocks/sign/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


@pytest.mark.django_db
class AuthorityAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')

    def test_list_authorities(self):
        Authority.objects.create(user=self.user, validator_type='government', stake=1000)
        response = self.client.get('/api/authorities/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
