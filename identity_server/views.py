from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from blockchain.models import Authority
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

class VerifyIdentityView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['Identity Server'],
        operation_description="Verify user identity (Authorities only)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'user_id': openapi.Schema(type=openapi.TYPE_INTEGER)},
        ),
        responses={200: "Verification result"},
    )
    def post(self, request):
        if not Authority.objects.filter(user=request.user).exists():
            return Response({'error': 'Only authorities can verify'}, status=403)
        user_id = request.data.get('user_id')
        # Mock verification
        return Response({'user_id': user_id, 'verified': True})
