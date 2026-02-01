import pytest
from rest_framework.test import APITestCase
from rest_framework import status

class APIGatewayTest(APITestCase):
    def test_gateway_status(self):
        response = self.client.get('/gateway/status/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'API Gateway is operational')
