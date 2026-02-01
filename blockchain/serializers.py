from rest_framework import serializers
from .models import Asset, Transaction, Block, Authority, BlockSignature

class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = '__all__'
        read_only_fields = ('current_owner',)

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

class BlockSignatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockSignature
        fields = '__all__'

class BlockSerializer(serializers.ModelSerializer):
    transactions = TransactionSerializer(many=True, read_only=True)
    signatures = BlockSignatureSerializer(many=True, read_only=True)

    class Meta:
        model = Block
        fields = '__all__'

class AuthoritySerializer(serializers.ModelSerializer):
    class Meta:
        model = Authority
        fields = '__all__'