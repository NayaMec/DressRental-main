from datetime import datetime
from decimal import Decimal

import factory
from vendedora.factories import VendedoraFactory
from cliente.factories import ClienteFactory
from item.factories import ItemFactory, VestidoLongoFactory, VestidoCurtoFactory, AcessorioFactory
from pagamento.factories import PagamentoClienteFactory, PagamentoAnuncianteFactory

from .models import Aluguel, AluguelItem


class AluguelFactory(factory.DjangoModelFactory):
    class Meta:
        model = Aluguel
    cliente = factory.SubFactory(ClienteFactory)
    vendedora = factory.SubFactory(VendedoraFactory)
    data_retirada = datetime(2020, 1, 1)
    data_devolucao = datetime(2020, 1, 5)
    uf = 'ES'

    @factory.post_generation
    def pagamentos_cliente_size(self, create, extracted, **kwargs):  # pylint: disable=unused-argument
        if extracted is None:
            PagamentoClienteFactory.create(aluguel=self)
        else:
            for _ in range(extracted):
                PagamentoClienteFactory.create(aluguel=self)
                



    #pagamentos_cliente = factory.RelatedFactoryList(PagamentoClienteFactory, 'aluguel', size=2)

    #olhar melhor em https://factoryboy.readthedocs.io/en/2.9.2/recipes.html#simple-many-to-many-relationship
    """
    @factory.post_generation
    def itens_sequencial(self, create, extracted, **kwargs):  # pylint: disable=unused-argument
        for Factory in [VestidoLongoFactory, VestidoCurtoFactory, AcessorioFactory]:
            if extracted is not None:
                item = Factory(__sequence=extracted)
            else:
                item = Factory()
            AluguelItemFactory.create(aluguel=self, item=item)
    """
    @factory.post_generation
    def itens(self, create, extracted, **kwargs):  # pylint: disable=unused-argument
        if isinstance(extracted, list):
            for item in extracted:
                AluguelItemFactory.create(aluguel=self, item=item, **kwargs)
        elif extracted is None:
            for Factory in [VestidoLongoFactory, VestidoCurtoFactory, AcessorioFactory]:
                item = Factory()
                AluguelItemFactory.create(aluguel=self, item=item, **kwargs)
        else:
            AluguelItemFactory.create(aluguel=self, item=extracted, **kwargs)

class AluguelItemFactory(factory.DjangoModelFactory):
    class Meta:
        model = AluguelItem
    aluguel = factory.SubFactory(AluguelFactory)
    item = factory.SubFactory(ItemFactory)
    # FIXME pegar valor negociado no item?
    valor_negociado = Decimal('100.01')

    @factory.post_generation
    def pagamentos_anunciante_size(self, create, extracted, **kwargs):  # pylint: disable=unused-argument
        if extracted is None:
            PagamentoAnuncianteFactory.create(aluguel_item=self)
        else:
            for _ in range(extracted):
                PagamentoAnuncianteFactory.create(aluguel_item=self)


    #pagamentos_anunciante = factory.RelatedFactoryList(
    #    PagamentoAnuncianteFactory, 'aluguel_item', size=2)

    @factory.post_generation
    def lavanderia(self, create, extracted, **kwargs):  # pylint: disable=unused-argument
        self.cadastra_lavanderia(self.item.valor_lavanderia)
