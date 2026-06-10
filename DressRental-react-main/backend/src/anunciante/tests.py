# pylint: disable=redefined-builtin
from datetime import datetime
from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from django.urls import reverse
from django.test.utils import override_settings
from django.core.files.storage import default_storage
from freezegun import freeze_time

from common.utils import AutoAPITestCase, WriteAPITestCase, ReadAPITestCase, GeneticModelAPITestCase
from common.factories import ConfiguracaoFactory

from item.factories import ItemFactory
from aluguel.factories import AluguelFactory

from item.models import Item
from .models import Anunciante, error_messages
from .factories import AnuncianteFactory
from .serializers import AnuncianteSerializer


class BaseAPITestCase(APITestCase):
    model_class = Anunciante
    model_factory = AnuncianteFactory
    serializer_class = AnuncianteSerializer
    base_url = 'anunciante'
    username = 'anunciante'
    permissions = []
    basic_create_attributes = ['nome', 'numero', 'uf']
    create_data = {
        "numero": "Numero",
        "nome": "Nome",
        "rg": "1234",
        "cpf": "858.125.190-05",
        "data_nascimento": "1980-01-01",
        "telefone": "(27) 3131-0000",
        "celular": "(27) 9.8888-7777",
        "email": "email@gmail.com",
        "facebook": "1234",
        "profissao": "Vendedora",
        "empresa": "Nenhuma",
        "logradouro": "Rua Sem Nome",
        "bairro": "Sem Bairro",
        "cidade": "Vitória",
        "uf": "ES",
        "cep": "29060-180"
    }
    basic_validate_data = {
        "ativo": True,
        "is_cliente": False,
        "foto_url": "/static/img/pessoa/default.jpg",
    }
    full_validate_data = {
        'facebook_url': 'https://facebook.com/1234',
        'foto_url':  '//graph.facebook.com/1234/picture?width=100&height=100',
    }
    detail_attributes = [
        'id', 'numero', 'nome', 'rg', 'cpf', 'data_nascimento',
        'telefone', 'celular', 'email', 'facebook', 'profissao',
        'empresa', 'logradouro', 'bairro', 'cidade', 'uf', 'cep',
        'ativo', 'foto_url', 'facebook_url', 'is_cliente',
        'has_contrato', 'is_DressRental'
    ]
    update_data = {
        'nome': 'Novo Nome'
    }


class SimpleAPITestCase(AutoAPITestCase, BaseAPITestCase):
    pass


class UnauthorizedAPITestCase(ReadAPITestCase, BaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ErrorAPITestCase(WriteAPITestCase, BaseAPITestCase):

    def build_instance(self, **kwargs):
        instance = self.model_factory.build(**kwargs)
        instance.nome = ""
        instance.numero = 0
        instance.uf = None
        return instance

    def create_intance(self, **kwargs):
        instance = self.model_factory.create(**kwargs)
        instance.itens.create(referencia="1")
        return instance

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("numero"), [error_messages['numero_required']])
        self.assertEqual(
            response.data.get("nome"), [error_messages['nome_required']])
        self.assertEqual(
            response.data.get("uf"), [error_messages['uf_required']])

    def assert_delete(self, response, id):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, [error_messages['itens_empty']])

    def test_update(self):
        instance = self.model_factory.create()
        duplicado = self.model_factory.create()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['numero'] = duplicado.numero
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("numero"), [error_messages['numero_unique']])

    def test_desativar_error(self):
        pass  # TODO com itens alugados ou reservados


class ModelAPIExtraTestCase(GeneticModelAPITestCase, BaseAPITestCase):

    def test_filter_ativo_false(self):
        self.create_intance()
        self.create_intance(ativo=False)
        url = self.get_list_url()

        response = self.client.get(url, {'ativo': 'false'})
        self.assertGreaterEqual(response.data.get('count'), 1)
        self.assertFalse(any([o.get('ativo')
                              for o in response.data.get('results')]))

    def test_filter_ativo_default(self):
        self.create_intance()
        self.create_intance(ativo=False)
        url = self.get_list_url()

        response = self.client.get(url)
        self.assertGreaterEqual(response.data.get('count'), 1)
        self.assertTrue(all([o.get('ativo')
                             for o in response.data.get('results')]))

    def test_filter_ativo_all(self):
        self.create_intance()
        self.create_intance(ativo=False)
        url = self.get_list_url()

        response = self.client.get(url, {'ativo': 'all'})
        self.assertGreaterEqual(response.data.get('count'), 1)
        ativos = [o.get('ativo') for o in response.data.get('results')]
        self.assertFalse(all(ativos))
        self.assertTrue(any(ativos))

    def test_filter_search(self):
        instance_nome = self.create_intance()
        instance_nome.nome = "Teste 12345"
        instance_nome.save()
        instance_numero = self.create_intance()
        instance_numero.numero = 1234
        instance_numero.save()
        self.create_intance()
        url = self.get_list_url()
        response = self.client.get(url, {'search': '1234'})
        self.assertEqual(response.data.get('count'), 2)


@override_settings(BASE_TEMPLATE='teste')
class ModelAPIActionsPostTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_ativar(self):
        instance = self.create_intance(ativo=False)
        ItemFactory(anunciante=instance)
        url = reverse('anunciante-ativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('ativo'))

    def test_desativar(self):
        instance = self.create_intance()
        ItemFactory(anunciante=instance)
        url = reverse('anunciante-desativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data.get('ativo'))

    def test_contrato(self):
        instance = self.create_intance()
        default_storage.delete(instance.get_contrato_path())

        url = reverse('anunciante-contrato', kwargs={'pk': instance.id})
        data = {
            "nacionalidade": "brasileira",
            "data": "2020-01-01"
        }

        contrato_anterior = instance.has_contrato()
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(contrato_anterior)
        self.assertTrue(response.data.get('has_contrato'))
        self.assertTrue(instance.has_contrato())

    def test_cliente(self):
        instance = self.create_intance()
        url = reverse('anunciante-cliente', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        nome = instance.nome
        instance.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('is_cliente'))
        self.assertTrue(instance.is_cliente)
        self.assertEqual(instance.nome, nome)


@override_settings(BASE_TEMPLATE='teste')
class ModelAPIActionsGetTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_contrato_notfound(self):
        instance = self.create_intance()
        default_storage.delete(instance.get_contrato_path())
        url = reverse('anunciante-contrato', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_contrato(self):
        instance = self.create_intance()
        instance.create_contrato({
            "nacionalidade": "brasileira",
            "data": datetime(2020, 1, 1)
        })
        url = reverse('anunciante-contrato', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_itens(self):
        instance = self.create_intance()
        ItemFactory(anunciante=instance)
        ItemFactory(anunciante=instance)
        url = reverse('anunciante-itens', kwargs={'pk': instance.id})
        response = self.client.get(url)
        # FIXME poderia validar os campos
        self.assertGreaterEqual(response.data.get('count'), 1)

    def test_pagamentos(self):
        instance = self.create_intance()
        item = ItemFactory(anunciante=instance)
        AluguelFactory(itens=[item])
        url = reverse('anunciante-pagamentos', kwargs={'pk': instance.id})
        response = self.client.get(url)
        # FIXME poderia validar os campos
        self.assertGreaterEqual(response.data.get('count'), 1)

    @freeze_time('2020-02-01')
    def test_pendencias(self):
        instance = self.create_intance()
        item = ItemFactory(anunciante=instance)
        aluguel = AluguelFactory(itens=[item], itens__pagamentos_anunciante_size=0)
        url = reverse('anunciante-pendencias', kwargs={'pk': instance.id})
        response = self.client.get(url)
        # FIXME poderia validar os campos
        self.assertGreaterEqual(response.data.get('count'), 1)

    @freeze_time('2020-02-01')
    def test_total_pendente(self):
        instance = self.create_intance()
        item = ItemFactory(anunciante=instance)
        aluguel = AluguelFactory(itens=[item], itens__pagamentos_anunciante_size=0)
        url = reverse('anunciante-total-pendente', kwargs={'pk': instance.id})
        response = self.client.get(url)
        # FIXME controlar valores pelo item
        self.assertEqual(response.data.get('valor_total'), Decimal('32.50'))

    @freeze_time('2020-02-01')
    def test_total_pago(self):
        instance = self.create_intance()
        item = ItemFactory(anunciante=instance)
        aluguel = AluguelFactory(itens=[item], itens__pagamentos_anunciante_size=1)
        url = reverse('anunciante-total-pago', kwargs={'pk': instance.id})
        response = self.client.get(url)
        # FIXME controlar valores pelo item
        self.assertEqual(response.data.get('valor_total'), Decimal('100.01'))


@override_settings(BASE_TEMPLATE='teste')
class ModelContratoTestCase(APITestCase):

    def test_render_contrato(self):
        ConfiguracaoFactory.create()
        instance = AnuncianteFactory.create(
            nome="Nome Anunciante",
            rg="1234",
            cpf="858.125.190-05",
            data_nascimento=datetime(2020, 1, 1),
            telefone="(27) 3131-0000",
            celular="(27) 9.8888-7777",
            email="email@gmail.com",
            facebook="1234",
            profissao="Vendedora",
            empresa="Nenhuma",
            logradouro="",
            bairro="Sem Bairro",
            cidade="Vitória",
            uf="ES",
            cep="29060-180"
        )
        Item.objects.create(
            anunciante=instance,
            referencia="REF1",
            valor_aluguel=Decimal('100.11'),
            valor_caucao=Decimal('100.11'),
        )
        Item.objects.create(
            anunciante=instance,
            referencia="REF2",
            data_entrada=datetime(2020, 1, 1),
            descricao="Descricao do Item",
            valor_aluguel=Decimal('100.11'),
            valor_caucao=Decimal('100.11'),
        )
        data = {
            "nacionalidade": "brasileira",
            "data": datetime(2020, 1, 1),
        }
        contrato_string = instance.render_contrato(data)
        contrato = """Contrato Anunciante Teste
            Nome Anunciante
            brasileira
            858.125.190-05
            _____________________________
            Sem Bairro
            Vitória
            ES
            (27) 3131-0000
            32,5% (trinta e dois vírgula cinco porcento)
            67,5% (sessenta e sete vírgula cinco porcento)
            1 de janeiro de 2020

            REF2
            01/01/2020
            Descricao do Item
            100,11
            100,11

            REF1


            100,11
            100,11
            """.replace(" " * 12, "")
        self.assertEqual(contrato_string, contrato)
