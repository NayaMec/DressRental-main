from datetime import datetime
import factory
from item.factories import ItemFactory
from .models import Lavanderia, EmpresaLavanderia


class EmpresaLavanderiaFactory(factory.DjangoModelFactory):
    class Meta:
        model = EmpresaLavanderia
    nome = factory.Sequence(lambda n: f'Empresa Lavanderia Teste {n}')


class LavanderiaFactory(factory.DjangoModelFactory):
    class Meta:
        model = Lavanderia
    item = factory.SubFactory(ItemFactory)
    data_inicio = datetime(2020, 1, 1)
    data_fim = datetime(2020, 1, 5)
    empresa = factory.SubFactory(EmpresaLavanderiaFactory)
    valor = 10
