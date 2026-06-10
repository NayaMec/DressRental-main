from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from vendedora.models import Vendedora


class Command(BaseCommand):
    help = 'Cadastra usuarios para as vendedoras'

    def handle(self, *args, **options):
        for vendedora in Vendedora.objects.all():
            vendedora.get_user()
