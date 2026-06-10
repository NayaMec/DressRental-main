# pylint: disable=protected-access
from decimal import Decimal
from base64 import b64encode
import factory
from anunciante.factories import AnuncianteFactory
from .models import Item


class ItemFactory(factory.DjangoModelFactory):
    class Meta:
        model = Item
    referencia = factory.Sequence(lambda n: f'REFIT{n}')
    tipo = 'V'
    longo = 0
    valor_aluguel = Decimal('100.00')
    valor_caucao = Decimal('200.00')
    anunciante = factory.SubFactory(AnuncianteFactory)
    url = None


class VestidoLongoFactory(ItemFactory):
    referencia = factory.Sequence(lambda n: f'REFVL{n}')
    tipo = 'V'
    longo = 1
    descricao = "Vestido Longo"
    url = factory.django.ImageField(color='blue', width=2048, height=1024)


class VestidoCurtoFactory(ItemFactory):
    referencia = factory.Sequence(lambda n: f'REFVC{n}')
    tipo = 'V'
    longo = 0
    url = factory.django.ImageField(color='red', width=2048, height=1024)


class AcessorioFactory(ItemFactory):
    referencia = factory.Sequence(lambda n: f'REFAC{n}')
    tipo = 'A'
    descricao = "Acessório"
    url = factory.django.ImageField(color='green', width=2048, height=1024)


def teste_image():
    image = factory.django.ImageField(
        color='blue', width=2048, height=1024)._make_data({})
    url_image = 'data:image/jpeg;base64,{0}'.format(b64encode(image).decode())
    return url_image
