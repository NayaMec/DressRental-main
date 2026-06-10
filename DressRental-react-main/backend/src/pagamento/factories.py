from datetime import datetime
from decimal import Decimal
import factory
from .models import PagamentoCliente, PagamentoAnunciante


class PagamentoClienteFactory(factory.DjangoModelFactory):
    class Meta:
        model = PagamentoCliente
    tipo = "DINHEIRO"
    valor = Decimal('100.01')
    data = datetime(2020, 1, 1)


class PagamentoAnuncianteFactory(factory.DjangoModelFactory):
    class Meta:
        model = PagamentoAnunciante
    tipo = "DINHEIRO"
    valor = Decimal('100.01')
    data = datetime(2020, 1, 1)
