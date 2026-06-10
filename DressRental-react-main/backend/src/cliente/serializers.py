from rest_framework import serializers
from .models import Cliente, PreferenciaCor, error_messages


class CorRelatedField(serializers.RelatedField):
    def to_representation(self, value):
        return str(value)

    def to_internal_value(self, data):
        return data

    def get_queryset(self):
        return PreferenciaCor.objects.all() # pragma: no cover


class ClienteSerializer(serializers.ModelSerializer):
    data_nascimento = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)
    data_medida = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)

    class Meta:
        model = Cliente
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
            'profissao',
            'empresa',
            'logradouro',
            'bairro',
            'cidade',
            'uf',
            'cep',

            'altura',
            'cor_cabelo',
            'tamanho_vestido',
            'tamanho_blusa',
            'tamanho_calca',
            'tamanho_calcado',

            'p_roupas_monocromaticas',
            'p_roupas_estampadas',
            'p_marca_estilo',
            'p_quem_indicou',
            'p_procura',
            'p_encontrou',
            'p_ja_alugou_roupas',
            'p_receber_atualizacoes',
            'p_alugaria_pela_net',
            'p_sugestoes',

            'cores',
            'is_anunciante',
            'facebook_url',
            'foto_url',

            'data_medida',
            'busto',
            'cintura',
            'quadril',
            'ombro_chao',
            'altura_salto',
            'url_corpo_inteiro'
        )
        read_only_fields = ('id', 'foto_url', 'facebook_url', 'is_anunciante')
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

    is_anunciante = serializers.SerializerMethodField()
    foto_url = serializers.SerializerMethodField()
    facebook_url = serializers.SerializerMethodField()
    cores = CorRelatedField(many=True, required=False, allow_null=True)

    def get_is_anunciante(self, value):
        return value.is_anunciante()

    def get_foto_url(self, value):
        return value.get_foto_url(self.context.get('request'))

    def get_facebook_url(self, value):
        return value.get_facebook_url()

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            if attr == 'cores':
                instance.set_cores(value)
            else:
                setattr(instance, attr, value)
        instance.save()
        return instance

    def create(self, validated_data):
        cores = validated_data.pop('cores', [])
        instance = Cliente.objects.create(**validated_data)
        instance.set_cores(cores)
        return instance
