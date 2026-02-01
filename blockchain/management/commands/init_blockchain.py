from django.core.management.base import BaseCommand
from blockchain.models import Block

class Command(BaseCommand):
    help = 'Initialize the blockchain with genesis block'

    def handle(self, *args, **options):
        if Block.objects.exists():
            self.stdout.write(self.style.WARNING('Blockchain already initialized'))
            return
        genesis = Block.objects.create(
            index=0,
            previous_hash='0' * 64,
            nonce=0
        )
        self.stdout.write(self.style.SUCCESS('Genesis block created'))