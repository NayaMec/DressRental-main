# pylint: disable=abstract-method
from datetime import datetime
from rest_framework import serializers
from rest_framework.validators import ValidationError
from rest_framework.validators import UniqueValidator
from .models import Anunciante, error_messages


class AnuncianteContratoSerializer(serializers.Serializer):
    nacionalidade = serializers.CharField(required=False, allow_blank=True)
    data = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"],
        required=False, allow_null=True)
    
    def validate_nacionalidade(self, value):
        return value or 'brasileira'
    
    def validate_data(self, value):
        return value or datetime.now()


class AnuncianteSerializer(serializers.ModelSerializer):
    data_nascimento = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)

    class Meta:
        model = Anunciante
        fields = (
            'id',
            'numero',
            'nome',
            'rg',
            'cpf',
            'data_nascimento',
            'telefone',
            'celular',
            'email',
            'facebook',
            'profissao',
            'empresa',
            'logradouro',
            'bairro',
            'cidade',
            'uf',
            'cep',
            'ativo',
            'foto_url',
            'facebook_url',
            'is_cliente',
            'has_contrato',
            'is_DressRental',
        )
        read_only_fields = ('id', 'ativo', 'foto_url', 'facebook_url',
                            'is_cliente', 'has_contrato', 'is_DressRental')
        extra_kwargs = {
            "numero": {
                "required": True,
                "allow_null": False,
                "error_messages": {
                    "required": error_messages["numero_required"],
                    "null": error_messages["numero_required"],
                },
                "validators": [UniqueValidator(
                    queryset=Anunciante.objects.all(),
                    message=error_messages["numero_unique"],
                )]
            },
            "uf": {
                "required": True,
                "allow_null": False,
                "error_messages": {
                    "required": error_messages["uf_required"],
                    "null": error_messages["uf_required"],
                }
            },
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

    is_cliente = serializers.SerializerMethodField()
    has_contrato = serializers.SerializerMethodField()
    foto_url = serializers.SerializerMethodField()
    is_DressRental = serializers.SerializerMethodField()
    facebook_url = serializers.SerializerMethodField()

    def validate_numero(self, value):
        if not value:
            raise ValidationError(error_messages["numero_required"])
        return value

    def get_is_cliente(self, value):
        return value.is_cliente()

    def get_has_contrato(self, value):
        return value.has_contrato()

    def get_foto_url(self, value):
        return value.get_foto_url(self.context.get('request'))

    def get_is_DressRental(self, value):
        return value.is_DressRental()

    def get_facebook_url(self, value):
        return value.get_facebook_url()
