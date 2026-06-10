# pylint: disable=abstract-method
from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Configuracoes


class NameTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['name'] = user.first_name
        return token

class EmptySerializer(serializers.Serializer):
    pass


class ConfiguracoesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Configuracoes
        fields = (
            'lavagem_vc',
            'lavagem_vl',
            'percentual_anunciante',
            'percentual_vendedora',
            'percentual_reserva',
        )

class UserSerializer(serializers.ModelSerializer):
    nome = serializers.SerializerMethodField()
    class Meta:
        model = get_user_model()
        fields = (
            'id',
            'nome',
            'vendedora',
        )
    
    def get_nome(self, value):
        if hasattr(value, 'vendedora'):
            return value.vendedora.nome
        if value.get_full_name():
            return value.get_full_name()
        return value.username
