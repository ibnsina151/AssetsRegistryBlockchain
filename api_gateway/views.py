from rest_framework.views import APIView
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema

class GatewayStatusView(APIView):
    @swagger_auto_schema(
        tags=['API Gateway'],
        operation_description="Check gateway status",
        responses={200: "Gateway OK"},
    )
    def get(self, request):
        return Response({'status': 'API Gateway is operational'})
