from decimal import Decimal
from rest_framework import serializers
#from common.enums import TIPO_PAGAMENTO_ANUNCIANTE, TIPO_PAGAMENTO_CLIENTE
from pagamento.models import PagamentoCliente, PagamentoAnunciante
from lavanderia.models import Lavanderia
from aluguel.models import Aluguel, AluguelItem


class TotalSerializer(serializers.Serializer):
    mes = serializers.CharField(required=False, default="-")
    nome = serializers.CharField(required=False, default="Total")
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2)

class TotalRealSerializer(serializers.Serializer):
    mes = serializers.CharField()
    clientes = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    anunciantes = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    lavanderias = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    valor_liquido = serializers.DecimalField(
        max_digits=10, decimal_places=2)

class PagamentoClienteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='aluguel.id', required=False)
    #tipo = serializers.ChoiceField(choices=TIPO_PAGAMENTO_CLIENTE)
    nome = serializers.CharField(source='aluguel.cliente.nome')
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    data = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])

    class Meta:
        model = PagamentoCliente
        fields = (
            'id',
            'valor',
            'nome',
            'data',
        )

class LavanderiaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    #tipo = serializers.ChoiceField(choices=TIPO_PAGAMENTO_CLIENTE)
    nome = serializers.CharField(source='empresa.nome')
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    data = serializers.DateTimeField(
        source='data_inicio',
        format="%Y-%m-%d",
        input_formats=["%Y-%m-%d"])

    class Meta:
        model = Lavanderia
        fields = (
            'id',
            'valor',
            'nome',
            'data',
        )


class PagamentoAnuncianteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='aluguel_item.aluguel.id', required=False)
    #tipo = serializers.ChoiceField(choices=TIPO_PAGAMENTO_ANUNCIANTE)
    nome = serializers.CharField(source='aluguel_item.item.anunciante.nome')
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    data = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])

    class Meta:
        model = PagamentoAnunciante
        fields = (
            'id',
            'valor',
            'nome',
            'data',
        )

class PendenciaAluguelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    status = serializers.CharField(required=False)
    cliente = serializers.DecimalField(source='total_previsto_cliente', max_digits=10, decimal_places=2)
    vendedora = serializers.DecimalField(source='total_previsto_vendedora', max_digits=10, decimal_places=2)
    anunciantes = serializers.DecimalField(source='total_previsto_anunciantes', max_digits=10, decimal_places=2)
    lavanderia = serializers.DecimalField(source='total_previsto_lavanderia', max_digits=10, decimal_places=2)
    DressRental = serializers.DecimalField(source='total_previsto_DressRental', max_digits=10, decimal_places=2)
    class Meta:
        model = Aluguel
        fields = (
            'id',
            'status',
            'cliente',
            'vendedora',
            'anunciantes',
            'lavanderia',
            'DressRental',
        )

class VendedoraSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='vendedora__id')
    nome = serializers.CharField(source='vendedora__nome')
    valor_itens = serializers.DecimalField(source='itens', max_digits=10, decimal_places=2)
    valor_previsto = serializers.DecimalField(source='previsto', max_digits=10, decimal_places=2)
    class Meta:
        model = Aluguel
        fields = (
            'id',
            'nome',
            'valor_itens',
            'valor_previsto',
        )

class PendenteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='item.anunciante.id')
    nome = serializers.CharField(source='item.anunciante.nome')
    data = serializers.DateTimeField(
        source='aluguel.data_retirada', format="%Y-%m-%d")
    valor = serializers.DecimalField(source='valor_previsto_anunciante', max_digits=10, decimal_places=2)
    class Meta:
        model = AluguelItem
        fields = (
            'id',
            'nome',
            'valor',
            'data',
        )