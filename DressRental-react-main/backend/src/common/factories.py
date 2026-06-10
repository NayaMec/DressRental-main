from datetime import datetime
from decimal import Decimal

import factory

from .models import Configuracoes


class ConfiguracaoFactory(factory.DjangoModelFactory):
    class Meta:
        model = Configuracoes
    lavagem_vc = Decimal(50)
    lavagem_vl = Decimal(100)
    percentual_anunciante = Decimal('0.325')
    percentual_vendedora = Decimal('0.025')
    percentual_reserva = Decimal('0.3')