from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from blockchain.models import Block, Authority
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

class ValidateBlockView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['Validator Node'],
        operation_description="Validate a block's consensus",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'block_id': openapi.Schema(type=openapi.TYPE_INTEGER)},
        ),
        responses={200: "Validation result"},
    )
    def post(self, request):
        block_id = request.data.get('block_id')
        try:
            block = Block.objects.get(id=block_id)
            is_valid = block.is_confirmed()
            return Response({
                'block_id': block_id,
                'is_valid': is_valid,
                'signatures_count': block.signatures.count()
            })
        except Block.DoesNotExist:
            return Response({'error': 'Block not found'}, status=404)
