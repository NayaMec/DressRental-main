# pylint: disable=abstract-method, arguments-differ
from rest_framework import serializers
from rest_framework.validators import ValidationError
from .models import Vendedora, error_messages
from django.contrib.auth.models import User


class VendedoraSerializer(serializers.ModelSerializer):
    data_nascimento = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)
    foto_url = serializers.SerializerMethodField()
    facebook_url = serializers.SerializerMethodField()
    is_current_user = serializers.SerializerMethodField()
    user = serializers.SerializerMethodField()
    user_username = serializers.SerializerMethodField()
    user_group = serializers.SerializerMethodField()

    class Meta:
        model = Vendedora
        fields = (
            'id',
            'nome',
            'rg',
            'cpf',
            'data_nascimento',
            'telefone',
            'celular',
            'email',
            'facebook',
            'logradouro',
            'bairro',
            'cidade',
            'uf',
            'cep',
            'facebook_url',
            'foto_url',
            'user',
            'user_username',
            'user_group',
            'is_current_user',
        )
        read_only_fields = ('id', 'foto_url', 'facebook_url', 'user', 'user_username')
        extra_kwargs = {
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

    def get_foto_url(self, value):
        return value.get_foto_url(self.context.get('request'))

    def get_facebook_url(self, value):
        return value.get_facebook_url()
    
    def get_is_current_user(self, value):
        request = self.context.get('request')
        if request and request.user:
            return value.user == request.user or request.user.has_perm('vendedora.change_vendedora')
    
    def get_user(self, value):
        user = value.get_user() if value and value.id else None
        return user.id if user else None

    def get_user_username(self, value):
        user = value.get_user() if value and value.id else None
        return user.username if user else None
    
    def get_user_group(self, value):
        user = value.get_user() if value and value.id else None
        return value.get_group() if user else None


class SenhaSerializer(serializers.ModelSerializer):
    senha_atual = serializers.CharField()
    senha_nova = serializers.CharField()
    senha_confirma = serializers.CharField()

    class Meta:
        model = User
        fields = ('senha_atual', 'senha_nova', 'senha_confirma')
    
    def validate_senha_atual(self, value):
        #user = self.context['request'].user    
        user = self.instance
        #if not user.has_usable_password():
        #    return value
        if not user.check_password(value):
            raise serializers.ValidationError("Senha atual não confere")
        return value

    def validate(self, value):
        if value.get('senha_nova') != value.get('senha_confirma'):
            raise ValidationError({'senha_confirma':'As senhas não conferem'})
        return value

class TotalVendedoraSerializer(serializers.Serializer):
    mes = serializers.CharField()
    valor_itens = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    valor_previsto = serializers.DecimalField(
        max_digits=10, decimal_places=2)
