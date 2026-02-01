from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Asset, Transaction, Block, Authority, BlockSignature
from .utils import sign_message, verify_signature
from django.utils import timezone
from django.db import transaction as db_transaction
from django.core.paginator import Paginator
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import AssetSerializer, TransactionSerializer, BlockSerializer, AuthoritySerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

@login_required
def asset_list(request):
    assets = Asset.objects.filter(current_owner=request.user)
    return render(request, 'blockchain/asset_list.html', {'assets': assets})

@login_required
def create_asset(request):
    try:
        authority = Authority.objects.get(user=request.user)
        if authority.validator_type != 'government':
            messages.error(request, 'Only Government Validators can register initial assets.')
            return redirect('asset_list')
    except Authority.DoesNotExist:
        messages.error(request, 'Only authorities can create assets.')
        return redirect('asset_list')

    if request.method == 'POST':
        asset_type = request.POST['asset_type']
        description = request.POST['description']
        identifier = request.POST['identifier']
        asset = Asset.objects.create(
            asset_type=asset_type,
            description=description,
            identifier=identifier,
            current_owner=request.user
        )
        messages.success(request, 'Asset registered successfully by Government Validator.')
        return redirect('asset_list')
    return render(request, 'blockchain/create_asset.html')

@login_required
def create_transaction_template(request):
    return render(request, 'blockchain/create_transaction.html')

@login_required
def transfer_asset(request, asset_id):
    asset = get_object_or_404(Asset, id=asset_id, current_owner=request.user)
    if request.method == 'POST':
        new_owner_id = request.POST['new_owner']
        new_owner = get_object_or_404(User, id=new_owner_id)
        # Check if current user has authority
        try:
            authority = Authority.objects.get(user=request.user)
            private_key = authority.private_key
        except Authority.DoesNotExist:
            messages.error(request, 'Only authorities can transfer assets.')
            return redirect('asset_list')

        # Create transaction
        transaction_data = f"{asset.id}{request.user.id}{new_owner.id}{timezone.now().isoformat()}"
        signature = sign_message(private_key, transaction_data)

        with db_transaction.atomic():
            trans = Transaction.objects.create(
                asset=asset,
                previous_owner=request.user,
                new_owner=new_owner,
                signature=signature
            )
            asset.current_owner = new_owner
            asset.save()
        messages.success(request, 'Asset transferred successfully. Pending block confirmation.')
        return redirect('asset_list')
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'blockchain/transfer_asset.html', {'asset': asset, 'users': users})

@login_required
def propose_block_template(request):
    return render(request, 'blockchain/propose_block.html')

@login_required
def propose_block(request):
    if not Authority.objects.filter(user=request.user).exists():
        messages.error(request, 'Only authorities can propose blocks.')
        return redirect('asset_list')

    pending_transactions = Transaction.objects.filter(block__isnull=True)
    if not pending_transactions:
        messages.info(request, 'No pending transactions.')
        return redirect('asset_list')

    last_block = Block.objects.order_by('-index').first()
    new_block = Block.objects.create(
        index=last_block.index + 1,
        previous_hash=last_block.hash,
        nonce=0  # For POA, no mining
    )
    new_block.transactions.set(pending_transactions)
    new_block.save()  # This will calculate hash

    messages.success(request, f'Block {new_block.index} proposed. Waiting for signatures.')
    return redirect('block_list')

@login_required
def sign_block(request, block_id):
    try:
        authority = Authority.objects.get(user=request.user)
    except Authority.DoesNotExist:
        messages.error(request, 'Only authorities can sign blocks.')
        return redirect('block_list')

    block = get_object_or_404(Block, id=block_id)
    if BlockSignature.objects.filter(block=block, authority=authority).exists():
        messages.info(request, 'You have already signed this block.')
        return redirect('block_list')

    # Sign the block hash
    signature = sign_message(authority.private_key, block.hash)
    BlockSignature.objects.create(block=block, authority=authority, signature=signature)
    messages.success(request, 'Block signed successfully.')

    # Check if now confirmed
    if block.is_confirmed():
        messages.success(request, f'Block {block.index} is now confirmed with sufficient signatures.')

    return redirect('block_list')

@login_required
def block_list(request):
    blocks = Block.objects.order_by('-index')
    # Add flag for whether user has signed each block
    for block in blocks:
        if hasattr(request.user, 'authority'):
            block.user_has_signed = block.signatures.filter(authority=request.user.authority).exists()
        else:
            block.user_has_signed = False
    return render(request, 'blockchain/block_list.html', {'blocks': blocks})

@login_required
def dashboard(request):
    # Get data for dashboard
    total_assets = Asset.objects.count()
    total_transactions = Transaction.objects.count()
    total_blocks = Block.objects.count()
    total_authorities = Authority.objects.count()

    # Recent blocks with pagination
    blocks_list = Block.objects.order_by('-index')
    paginator = Paginator(blocks_list, 10)  # Show 10 blocks per page
    page_number = request.GET.get('page')
    blocks_page = paginator.get_page(page_number)

    # Recent assets
    recent_assets = Asset.objects.order_by('-created_at')[:5]

    # Authorities
    authorities = Authority.objects.all()

    # System status
    latest_block = Block.objects.order_by('-index').first()
    pending_transactions = Transaction.objects.filter(block__isnull=True).count()

    context = {
        'total_assets': total_assets,
        'total_transactions': total_transactions,
        'total_blocks': total_blocks,
        'total_authorities': total_authorities,
        'blocks_page': blocks_page,
        'recent_assets': recent_assets,
        'authorities': authorities,
        'latest_block': latest_block,
        'pending_transactions': pending_transactions,
    }
    return render(request, 'blockchain/dashboard.html', context)


# API ViewSets

class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['1. Asset Management'],
        operation_description="Register a new asset (Government only)",
        request_body=AssetSerializer,
        responses={201: AssetSerializer()},
        examples={
            'application/json': {
                "asset_type": "car",
                "description": "Red Toyota Camry",
                "identifier": "VIN123456789"
            }
        }
    )
    def create(self, request, *args, **kwargs):
        if not Authority.objects.filter(user=request.user, validator_type='government').exists():
            return Response({"error": "Only Government Validators can register assets"}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(current_owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['2. Transaction Management'],
        operation_description="Create a new transaction (Authorities only)",
        request_body=TransactionSerializer,
        responses={201: TransactionSerializer()},
        examples={
            'application/json': {
                "asset": 1,
                "new_owner": 2
            }
        }
    )
    def create(self, request, *args, **kwargs):
        if not Authority.objects.filter(user=request.user).exists():
            return Response({"error": "Only authorities can create transactions"}, status=status.HTTP_403_FORBIDDEN)
        asset = get_object_or_404(Asset, id=request.data['asset'], current_owner=request.user)
        new_owner = get_object_or_404(Authority, id=request.data['new_owner']).user
        transaction_data = f"{asset.id}{request.user.id}{new_owner.id}{timezone.now().isoformat()}"
        signature = sign_message(Authority.objects.get(user=request.user).private_key, transaction_data)
        trans = Transaction.objects.create(
            asset=asset,
            previous_owner=request.user,
            new_owner=new_owner,
            signature=signature
        )
        asset.current_owner = new_owner
        asset.save()
        serializer = self.get_serializer(trans)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BlockViewSet(viewsets.ModelViewSet):
    queryset = Block.objects.all()
    serializer_class = BlockSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        tags=['3. Blockchain Management'],
        operation_description="Propose a new block (Authorities only)",
        responses={201: BlockSerializer()},
    )
    @action(detail=False, methods=['post'])
    def propose(self, request):
        if not Authority.objects.filter(user=request.user).exists():
            return Response({"error": "Only authorities can propose blocks"}, status=status.HTTP_403_FORBIDDEN)
        pending_transactions = Transaction.objects.filter(block__isnull=True)
        if not pending_transactions:
            return Response({"error": "No pending transactions"}, status=status.HTTP_400_BAD_REQUEST)
        last_block = Block.objects.order_by('-index').first()
        new_block = Block.objects.create(
            index=last_block.index + 1,
            previous_hash=last_block.hash,
            nonce=0
        )
        new_block.transactions.set(pending_transactions)
        new_block.save()
        serializer = self.get_serializer(new_block)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        tags=['3. Blockchain Management'],
        operation_description="Sign a proposed block",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'block_id': openapi.Schema(type=openapi.TYPE_INTEGER)},
        ),
        responses={200: "Signed"},
        examples={
            'application/json': {"block_id": 1}
        }
    )
    @action(detail=False, methods=['post'])
    def sign(self, request):
        try:
            authority = Authority.objects.get(user=request.user)
        except Authority.DoesNotExist:
            return Response({"error": "Only authorities can sign"}, status=status.HTTP_403_FORBIDDEN)
        block = get_object_or_404(Block, id=request.data['block_id'])
        if BlockSignature.objects.filter(block=block, authority=authority).exists():
            return Response({"error": "Already signed"}, status=status.HTTP_400_BAD_REQUEST)
        signature = sign_message(authority.private_key, block.hash)
        BlockSignature.objects.create(block=block, authority=authority, signature=signature)
        return Response({"message": "Block signed"}, status=status.HTTP_200_OK)


class AuthorityViewSet(viewsets.ModelViewSet):
    queryset = Authority.objects.all()
    serializer_class = AuthoritySerializer
    permission_classes = [IsAuthenticated]
