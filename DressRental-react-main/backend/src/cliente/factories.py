import factory
from .models import Cliente


class ClienteFactory(factory.DjangoModelFactory):

    class Meta:
        model = Cliente
    nome = factory.Sequence(lambda n: f'Cliente Teste {n}')
    uf = 'ES'
