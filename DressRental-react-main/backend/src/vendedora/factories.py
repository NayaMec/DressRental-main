import factory
from .models import Vendedora


class VendedoraFactory(factory.DjangoModelFactory):

    class Meta:
        model = Vendedora
    nome = factory.Sequence(lambda n: f'Vendedora Teste {n}')
    uf = 'ES'
