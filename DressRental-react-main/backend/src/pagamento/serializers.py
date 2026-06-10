from decimal import Decimal
from rest_framework import serializers
from common.enums import TIPO_PAGAMENTO_ANUNCIANTE, TIPO_PAGAMENTO_CLIENTE
from .models import PagamentoCliente, PagamentoAnunciante


class PagamentoClienteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    tipo = serializers.ChoiceField(choices=TIPO_PAGAMENTO_CLIENTE)
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    data = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])

    class Meta:
        model = PagamentoCliente
        fields = (
            'id',
            'valor',
            'tipo',
            'data',
        )


class PagamentoAnuncianteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    tipo = serializers.ChoiceField(choices=TIPO_PAGAMENTO_ANUNCIANTE)
    valor = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    data = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])

    class Meta:
        model = PagamentoAnunciante
        fields = (
            'id',
            'valor',
            'tipo',
            'data',
        )
