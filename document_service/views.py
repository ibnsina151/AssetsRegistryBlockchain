from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Document
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

class UploadDocumentView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['Document Service'],
        operation_description="Upload a document (metadata only)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'title': openapi.Schema(type=openapi.TYPE_STRING),
                'doc_type': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
        responses={201: "Document uploaded"},
    )
    def post(self, request):
        doc = Document.objects.create(
            user=request.user,
            title=request.data['title'],
            doc_type=request.data['doc_type'],
            hash='mockhash'  # Mock hash
        )
        return Response({'id': doc.id, 'title': doc.title})
