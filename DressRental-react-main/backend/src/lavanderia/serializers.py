# pylint: disable=arguments-differ, abstract-method
from rest_framework import serializers
from rest_framework.validators import ValidationError

from .models import EmpresaLavanderia, Lavanderia, error_messages


class EmpresaLavanderiaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmpresaLavanderia
        fields = (
            'id',
            'nome',
            'is_DressRental'
        )
        read_only_fields = ('id', 'is_DressRental')
        extra_kwargs = {
            "nome": {
                "required": True,
                "allow_null": False,
                "allow_blank": False,
                "error_messages": {
                    "required": error_messages["nome_required"],
                    "null": error_messages["nome_required"],
                    "blank": error_messages["nome_required"],
                }
            },
        }


class LavanderiaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    item_referencia = serializers.CharField(
        source='item.referencia', read_only=True)
    data_inicio = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    data_fim = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    empresa_nome = serializers.CharField(source='empresa.nome', read_only=True)
    aluguel = serializers.IntegerField(
        source='aluguel_item_lavanderia.aluguel_item.aluguel.id',
        read_only=True,
    )

    class Meta:
        model = Lavanderia
        fields = (
            'id',
            'item',
            'item_referencia',
            'status',
            'data_inicio',
            'data_fim',
            'valor',
            'empresa',
            'empresa_nome',
            'aluguel',
            'is_atrasado',
        )
        read_only_fields = ('id', )
        #extra_kwargs = {
        #    'status': {'required': False, 'allow_null': True, "error_messages": {"required": "O status é requerido.", "null": "O status é não pode ser nulo."}},
        #    'valor': {'required': True, 'allow_null': False, "error_messages": {"required": "O valor é requerido.", "null": "O valor é não pode ser nulo."}}
        #}

    def validate(self, value):
        lavanderia = None
        if self.instance:
            lavanderia = self.instance.id
        elif value.get('id'): # pragma: no cover
            lavanderia = value.get('id')
        if value['data_fim'] < value['data_inicio']:
            raise ValidationError(
                {'data_fim': error_messages['data_fim_greater']})
        value['item'].is_disponivel(
            value['data_inicio'],
            value['data_fim'],
            lavanderia=lavanderia,
            raise_exception='item')
        return value


class IrSerializer(serializers.Serializer):
    empresa = serializers.PrimaryKeyRelatedField(
        queryset=EmpresaLavanderia.objects.all())
