# pylint: disable=abstract-method, arguments-differ
from datetime import datetime, timedelta
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from item.models import Item
from common.enums import (
    UFS, STATUS_ALUGUEL, ESTADO_CIVIL)

from pagamento.serializers import PagamentoClienteSerializer, PagamentoAnuncianteSerializer
from lavanderia.serializers import LavanderiaSerializer

from .models import Aluguel, AluguelItem, AluguelItemLavanderia


class AluguelContratoSerializer(serializers.Serializer):
    nacionalidade = serializers.CharField()
    estado_civil = serializers.ChoiceField(choices=ESTADO_CIVIL)
    data = serializers.DateTimeField(format="%Y-%m-%d", input_formats=["%Y-%m-%d"])


class SimpleItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = (
            'id',
            'referencia',
        )


class AluguelItemCompletoSerializer(serializers.ModelSerializer):
    item_referencia = serializers.CharField(source='item.referencia')
    email_status = serializers.CharField(source='email.event.status', allow_null=True)
    aluguel_cliente_none = serializers.CharField(source='aluguel.cliente.nome')
    aluguel_data_evento = serializers.DateTimeField(
        source='aluguel.data_evento', format="%Y-%m-%d", allow_null=True)
    aluguel_data_retirada = serializers.DateTimeField(
        source='aluguel.data_retirada', format="%Y-%m-%d", allow_null=True)
    aluguel_data_devolucao = serializers.DateTimeField(
        source='aluguel.data_devolucao', format="%Y-%m-%d", allow_null=True)
    pagamentos_anunciante = PagamentoAnuncianteSerializer(many=True)
    total_pagamento_anunciante = serializers.DecimalField(max_digits=20, decimal_places=2)

    class Meta:
        model = AluguelItem
        fields = (
            'id',
            'aluguel',
            'aluguel_data_evento',
            'aluguel_data_retirada',
            'aluguel_data_devolucao',
            'aluguel_cliente_none',
            'item_referencia',
            'valor_negociado',
            'valor_previsto_cliente',
            'valor_previsto_anunciante',
            'total_pagamento_anunciante',
            'email_status',
            'pagamentos_anunciante',
            'anunciante_paga',
            'has_lavanderia',
        )
        read_only_fields = ('id',)


class SimpleAluguelItemSerializer(serializers.ModelSerializer):
    referencia = serializers.CharField(source='item.referencia')

    class Meta:
        model = AluguelItem
        fields = (
            'referencia',
        )


class AluguelSimpleSerializer(serializers.ModelSerializer):
    data_retirada = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    data_devolucao = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])

    itens = SimpleAluguelItemSerializer(source='aluguel_itens', many=True)

    class Meta:
        model = Aluguel
        fields = (
            'id',
            'data_retirada',
            'data_devolucao',
            'status',
            'itens'
        )


class AluguelListSerializer(serializers.ModelSerializer):
    data_retirada = serializers.DateTimeField(format="%Y-%m-%d")
    data_devolucao = serializers.DateTimeField(format="%Y-%m-%d")

    cliente_nome = serializers.CharField(source='cliente.nome')

    itens = SimpleAluguelItemSerializer(source='aluguel_itens', many=True)

    class Meta:
        model = Aluguel
        fields = (
            'id',
            'data_retirada',
            'data_devolucao',
            'status',
            'cliente',
            'cliente_nome',
            'is_atrasado',
            'itens',
        )


class AluguelItemLavanderiaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False, allow_null=True)
    status = serializers.CharField(read_only=True)
    lavanderia_id = serializers.CharField(
        source='aluguel_item_lavanderia.lavanderia.id',
        read_only=True, allow_null=True)

    class Meta:
        model = AluguelItemLavanderia
        fields = (
            'id',
            'valor',
            'status',
            'lavanderia_id',
        )


class AluguelItemSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(
        required=False, allow_null=True)
    item_referencia = serializers.CharField(source='item.referencia', read_only=True)
    aluguel_item_lavanderia = AluguelItemLavanderiaSerializer(
        required=False, allow_null=True)
    class Meta:
        model = AluguelItem
        fields = (
            'id',
            'item',
            'item_referencia',
            'valor_negociado',
            'aluguel_item_lavanderia',
        )
    def validate(self, attrs):
        #raise ValidationError({'item':'Item duplicado x'})
        instance = self.parent.parent.instance
        dados_pai = self.parent.parent.initial_data
        #print(self.parent.parent.initial_data)
        data_devolucao = dados_pai.get('data_devolucao')
        data_retirada = dados_pai.get('data_retirada')
        if data_devolucao and data_retirada:
            data_devolucao = datetime.fromisoformat(data_devolucao).date()
            data_retirada = datetime.fromisoformat(data_retirada).date()
            aluguel_item_lavanderia = attrs.get('aluguel_item_lavanderia')
            #print("attrs", attrs)
            id_lavanderia = None
            id_aluguel = None
            if aluguel_item_lavanderia is not None:
                data_devolucao += timedelta(days=3)
                id_lavanderia = aluguel_item_lavanderia.get('id', None)
            if instance:
                id_aluguel = instance.id

            attrs['item'].is_disponivel(
                data_retirada,
                data_devolucao,
                aluguel=id_aluguel,
                lavanderia=id_lavanderia,
                raise_exception=f'item')
        return attrs


class AluguelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    data_retirada = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    data_devolucao = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    data_evento = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)
    data_reserva = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)
    uf = serializers.ChoiceField(choices=UFS)
    status = serializers.ChoiceField(
        choices=STATUS_ALUGUEL, required=False, allow_null=True, allow_blank=True)
    cliente_nome = serializers.CharField(source='cliente.nome', read_only=True)
    vendedora_nome = serializers.CharField(
        source='vendedora.nome', read_only=True)
    has_contrato = serializers.SerializerMethodField()
    has_lavanderias = serializers.SerializerMethodField()
    aluguel_itens = AluguelItemSerializer(many=True)
    pagamentos_cliente = PagamentoClienteSerializer(many=True, allow_null=True)
    total_pagamentos_cliente = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True)
    total_itens = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True)
    total_sem_lavanderia = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True)
    total_cancelamento = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Aluguel
        fields = (
            'id',
            'cliente',
            'cliente_nome',
            'vendedora',
            'vendedora_nome',
            'status',
            'data_reserva',
            'data_retirada',
            'data_devolucao',

            'has_contrato',
            'tipo_evento',
            'papel_evento',
            'local_evento',
            'cidade',
            'uf',
            'data_evento',
            'aluguel_itens',
            'pagamentos_cliente',
            'total_pagamentos_cliente',
            'observacao',
            'has_lavanderias',
            'total_itens',
            'total_sem_lavanderia',
            'total_cancelamento',
            'is_atrasado',

        )
    read_only_fields = ('id', 'cliente_nome', 'vendedora_nome')

    def validate(self, attrs):
        data_devolucao = attrs.get('data_devolucao')
        data_retirada = attrs.get('data_retirada')
        if data_devolucao and data_retirada:
            data_devolucao = data_devolucao.date()
            data_retirada = data_retirada.date()
            if data_devolucao <= data_retirada:
                raise ValidationError(
                    {"data_retirada": ['A data de retirada deve ser antes da data de devolução.']}
                )
        aluguel_itens = attrs.get('aluguel_itens')
        validations = []
        has_error = False
        if aluguel_itens:
            itens = []
            for item in aluguel_itens:
                if item['item'] in itens:
                    validations.append(
                        {'item': [f'Item %s duplicado'%item['item'].referencia]}
                    )
                    has_error = True
                else:
                    validations.append({})
                itens.append(item['item'])
            if has_error:
                raise ValidationError({'aluguel_itens':validations})
                
        return attrs

    def get_has_contrato(self, value):
        return value.has_contrato()

    def get_has_lavanderias(self, value):
        return value.has_lavanderias()

    def add_pagamentos(self, instance, pagamentos):
        for pagamento in pagamentos:
            instance.pagamentos_cliente.create(
                valor=pagamento.get('valor'),
                tipo=pagamento.get('tipo'),
                data=pagamento.get('data'),
            )
    
    def update_pagamentos(self, instance, pagamentos):
        from pagamento.models import PagamentoCliente
        for pagamento in pagamentos:
            paagamento_cliente = PagamentoCliente.objects.get(id=pagamento.get('id'), aluguel=instance)
            paagamento_cliente.tipo = pagamento.get('tipo')
            paagamento_cliente.valor = pagamento.get('valor')
            paagamento_cliente.data = pagamento.get('data')
            paagamento_cliente.save()

    def add_itens(self, instance, itens):
        for item in itens:
            aluguel_item = AluguelItem.objects.create(
                aluguel=instance,
                item=item.get('item'),
                valor_negociado=item.get('valor_negociado'),
            )
            if item.get('aluguel_item_lavanderia') is not None:
                aluguel_item.cadastra_lavanderia(
                    item.get('aluguel_item_lavanderia').get('valor')
                )
    
    def update_itens(self, instance, itens):
        for item in itens:
            aluguel_item = AluguelItem.objects.get(id=item.get('id'), aluguel=instance)
            aluguel_item.item = item.get('item')
            aluguel_item.valor_negociado = item.get('valor_negociado')
            aluguel_item.save()
            if item.get('aluguel_item_lavanderia') is not None:
                aluguel_item.cadastra_lavanderia(
                    item.get('aluguel_item_lavanderia').get('valor')
                )

    def create(self, validated_data):
        itens = validated_data.pop('aluguel_itens')
        pagamentos = validated_data.pop('pagamentos_cliente') or []
        instance = Aluguel.objects.create(**validated_data)
        self.add_itens(instance, itens)
        self.add_pagamentos(instance, pagamentos)
        return instance

    def update_lista(self, instance, attr, lista, add_method, update_method):
        #print('lista', lista)

        queryset = getattr(instance, attr)
        atual = set(queryset.values_list('id', flat=True))
        salvo = {item.get('id') for item in lista if item.get('id')}
        queryset.filter(id__in=(atual - salvo)).delete()

        novos = [item for item in lista if not item.get('id')]
        add_method(instance, novos)

        alterados = [item for item in lista if item.get('id')]
        #print(alterados)
        update_method(instance, alterados)

    def update(self, instance, validated_data):

        itens = validated_data.pop('aluguel_itens')
        pagamentos = validated_data.pop('pagamentos_cliente') or []

        # nao atualiza vendedora e cliente
        validated_data.pop('vendedora')
        validated_data.pop('cliente')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        self.update_lista(instance, 'aluguel_itens', itens, self.add_itens, self.update_itens)
        self.update_lista(instance, 'pagamentos_cliente',
                          pagamentos, self.add_pagamentos, self.update_pagamentos)
        
        if instance.is_cancelado():
            instance.cancelar_lavanderias()

        return instance


class DevolucaoAluguelSerializer(serializers.Serializer):
    enviar_email = serializers.BooleanField()


class RetiradaAluguelSerializer(serializers.Serializer):
    pagamentos_cliente = PagamentoClienteSerializer(many=True, required=False)


class CancelarAluguelSerializer(serializers.Serializer):
    pagamentos_cliente = PagamentoClienteSerializer(many=True, required=False)


class PagamentoAluguelItemSerializer(serializers.Serializer):
    pagamentos_anunciante = PagamentoAnuncianteSerializer(many=True)


class AluguelLavanderiaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    data_retirada = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    data_devolucao = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"])
    cliente_nome = serializers.CharField(source='cliente.nome', read_only=True)

    lavanderias = LavanderiaSerializer(many=True)

    class Meta:
        model = Aluguel
        fields = (
            'id',
            'cliente',
            'cliente_nome',
            'data_retirada',
            'data_devolucao',
            'lavanderias',
        )
    read_only_fields = ('id', 'cliente_nome', 'vendedora_nome')

class AluguelCaixaSerializer(serializers.ModelSerializer):
    data_retirada = serializers.DateTimeField(format="%Y-%m-%d")
    data_devolucao = serializers.DateTimeField(format="%Y-%m-%d")
    itens = serializers.CharField(source='nome_itens')
    valor_itens = serializers.DecimalField(source='valor_negociado', max_digits=10, decimal_places=2)
    valor_previsto = serializers.DecimalField(source='total_previsto_vendedora', max_digits=10, decimal_places=2)

    class Meta:
        model = Aluguel
        fields = (
            'id',
            'data_retirada',
            'data_devolucao',
            'itens',
            'valor_itens',
            'valor_previsto',
            'status',
        )
