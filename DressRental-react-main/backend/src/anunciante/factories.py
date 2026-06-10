import factory
from .models import Anunciante


class AnuncianteFactory(factory.DjangoModelFactory):

    class Meta:
        model = Anunciante
    nome = factory.Sequence(lambda n: f'Anunciante Teste {n}')
    numero = factory.Sequence(lambda n: n + 1)
    uf = 'ES'
    email = 'teste@DressRentaladmin.com'
