"""
Blockchain Models for Asset Ownership Tracking

Block Structure:
- Header: index, previous_hash, merkle_root, timestamp, nonce
- Payload: list of transactions

Transaction Structure:
- asset_id, previous_owner_id, new_owner_id, timestamp, signature, tx_hash
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import hashlib
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization

class Asset(models.Model):
    ASSET_TYPES = [
        ('land', 'Land'),
        ('house', 'House'),
        ('car', 'Car'),
        ('truck', 'Truck'),
        ('motorcycle', 'Motorcycle'),
        ('boat', 'Boat'),
        ('aircraft', 'Aircraft'),
    ]
    asset_type = models.CharField(max_length=20, choices=ASSET_TYPES)
    description = models.TextField()
    identifier = models.CharField(max_length=100, unique=True)  # e.g., VIN, address
    current_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_assets')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset_type} - {self.identifier}"

class Transaction(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
    previous_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions_as_previous')
    new_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions_as_new')
    timestamp = models.DateTimeField(default=timezone.now)
    signature = models.TextField()  # Signature by previous owner
    tx_hash = models.CharField(max_length=64, unique=True, blank=True)  # Hash of the transaction data

    def __str__(self):
        return f"Transfer {self.asset} from {self.previous_owner} to {self.new_owner}"

    def calculate_tx_hash(self):
        data = f"{self.asset.id}{self.previous_owner.id}{self.new_owner.id}{self.timestamp.isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()

    def save(self, *args, **kwargs):
        if not self.tx_hash:
            self.tx_hash = self.calculate_tx_hash()
        super().save(*args, **kwargs)

    def to_dict(self):
        return {
            'asset_id': self.asset.id,
            'previous_owner_id': self.previous_owner.id,
            'new_owner_id': self.new_owner.id,
            'timestamp': self.timestamp.isoformat(),
            'signature': self.signature,
            'tx_hash': self.tx_hash,
        }

def build_merkle_root(tx_hashes):
    if not tx_hashes:
        return '0' * 64
    if len(tx_hashes) == 1:
        return tx_hashes[0]
    while len(tx_hashes) > 1:
        if len(tx_hashes) % 2 != 0:
            tx_hashes.append(tx_hashes[-1])
        new_hashes = []
        for i in range(0, len(tx_hashes), 2):
            combined = tx_hashes[i] + tx_hashes[i+1]
            new_hashes.append(hashlib.sha256(combined.encode()).hexdigest())
        tx_hashes = new_hashes
    return tx_hashes[0]

class Block(models.Model):
    index = models.PositiveIntegerField(unique=True)
    timestamp = models.DateTimeField(default=timezone.now)
    transactions = models.ManyToManyField(Transaction)
    previous_hash = models.CharField(max_length=64)
    merkle_root = models.CharField(max_length=64, blank=True)
    hash = models.CharField(max_length=64, unique=True, blank=True)
    nonce = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Block {self.index}"

    def to_dict(self):
        return {
            'index': self.index,
            'timestamp': self.timestamp.isoformat(),
            'merkle_root': self.merkle_root,
            'previous_hash': self.previous_hash,
            'hash': self.hash,
            'nonce': self.nonce,
        }

    def get_payload(self):
        return [t.to_dict() for t in self.transactions.all()]

    def calculate_merkle_root(self):
        tx_hashes = [t.tx_hash for t in self.transactions.all()]
        return build_merkle_root(tx_hashes)

    def calculate_hash(self):
        # Block hash is hash of header
        header_string = f"{self.index}{self.previous_hash}{self.merkle_root}{self.timestamp}{self.nonce}"
        return hashlib.sha256(header_string.encode()).hexdigest()

    def is_confirmed(self):
        signatures = self.signatures.all()
        if len(signatures) < 3:
            return False
        types = set(sig.authority.validator_type for sig in signatures)
        if len(types) < 2:
            return False
        # Verify signatures
        for sig in signatures:
            if not verify_signature(sig.authority.public_key, self.hash, sig.signature):
                return False
        return True

    def save(self, *args, **kwargs):
        if self.pk:  # If block exists, calculate merkle from transactions
            self.merkle_root = self.calculate_merkle_root()
        if not self.hash:
            self.hash = self.calculate_hash()
        super().save(*args, **kwargs)

class Authority(models.Model):  # For POA + Stake
    VALIDATOR_TYPES = [
        ('government', 'Government Entity'),
        ('licensed_professional', 'Licensed Professional'),
        ('community', 'Community Validator'),
        ('property_owner', 'Property Owner'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    validator_type = models.CharField(max_length=25, choices=VALIDATOR_TYPES, default='community')
    stake = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # Stake amount for hybrid consensus
    public_key = models.TextField()  # PEM format
    private_key = models.TextField(null=True, blank=True)  # For demo purposes, in real app, store securely

    def __str__(self):
        return f"{self.validator_type}: {self.user.username}"

class BlockSignature(models.Model):
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='signatures')
    authority = models.ForeignKey(Authority, on_delete=models.CASCADE)
    signature = models.TextField()  # Signature of the block hash by the authority

    class Meta:
        unique_together = ('block', 'authority')

    def __str__(self):
        return f"Signature by {self.authority} on Block {self.block.index}"
