from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from blockchain.models import Authority
from blockchain.utils import generate_key_pair

class Command(BaseCommand):
    help = 'Create an authority user with type and stake'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str)
        parser.add_argument('validator_type', type=str, choices=['government', 'licensed_professional', 'community', 'property_owner'])
        parser.add_argument('--stake', type=float, default=0.0)

    def handle(self, *args, **options):
        username = options['username']
        validator_type = options['validator_type']
        stake = options['stake']
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password('password')
            user.save()
        private, public = generate_key_pair()
        Authority.objects.get_or_create(
            user=user,
            defaults={
                'validator_type': validator_type,
                'stake': stake,
                'public_key': public,
                'private_key': private
            }
        )
        self.stdout.write(self.style.SUCCESS(f'Authority {username} ({validator_type}, stake: {stake}) created'))