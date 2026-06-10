# pylint: disable=redefined-builtin
from rest_framework.test import APITestCase
from rest_framework import status

from django.urls import reverse

from common.utils import AutoAPITestCase, WriteAPITestCase, ReadAPITestCase, GeneticModelAPITestCase

from aluguel.factories import AluguelFactory

from .models import Cliente, error_messages
from .factories import ClienteFactory
from .serializers import ClienteSerializer


class BaseAPITestCase(APITestCase):
    model_class = Cliente
    model_factory = ClienteFactory
    serializer_class = ClienteSerializer
    base_url = 'cliente'
    username = 'cliente'
    permissions = []
    basic_create_attributes = ['nome', 'uf']
    create_data = {
        "nome": "Nome Teste",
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
        "cep": "29060-180",
        "altura": "1.76",
        "cor_cabelo": "Preto",
        "tamanho_vestido": "P",
        "tamanho_blusa": "P",
        "tamanho_calca": "P",
        "tamanho_calcado": "37",
        "p_roupas_monocromaticas": True,
        "p_roupas_estampadas": False,
        "p_marca_estilo": "",
        "p_quem_indicou": "Quem indicou",
        "p_procura": "O que procura",
        "p_encontrou": True,
        "p_ja_alugou_roupas": False,
        "p_receber_atualizacoes": True,
        "p_alugaria_pela_net": False,
        "p_sugestoes": "Sugestões pessoa",
        "cores": [
            "Azul",
        ],
    }
    basic_validate_data = {
        "is_anunciante": False,
        "foto_url": "/static/img/pessoa/default.jpg",
    }
    full_validate_data = {
        'facebook_url': 'https://facebook.com/1234',
        'foto_url':  '//graph.facebook.com/1234/picture?width=100&height=100',
    }
    detail_attributes = [
        'id', 'nome', 'rg', 'cpf', 'data_nascimento', 'telefone',
        'celular', 'email', 'facebook', 'profissao', 'empresa',
        'logradouro', 'bairro', 'cidade', 'uf', 'cep', 'altura',
        'cor_cabelo', 'tamanho_vestido', 'tamanho_blusa',
        'tamanho_calca', 'tamanho_calcado', 'p_roupas_monocromaticas',
        'p_roupas_estampadas', 'p_marca_estilo', 'p_quem_indicou',
        'p_procura', 'p_encontrou', 'p_ja_alugou_roupas',
        'p_receber_atualizacoes', 'p_alugaria_pela_net', 'p_sugestoes',
        'cores', 'is_anunciante', 'facebook_url', 'foto_url',
        'altura_salto',  'data_medida', 'url_corpo_inteiro', 'quadril', 'busto', 'ombro_chao', 'cintura'
    ]
    update_data = {
        'nome': 'Novo Nome',
        'cores': ['Amarelo']
    }


class SimpleAPITestCase(AutoAPITestCase, BaseAPITestCase):
    pass

class UpdateCorAPITestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_cor_mesma(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['cores'] = ['Azul']
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('cores'), ['Azul'])
    
    def test_cor_diferente(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['cores'] = ['Amarelo']
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('cores'), ['Amarelo'])
    
    def test_cor_nova(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['cores'] = ['Amarelo', 'Azul']
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(response.data.get('cores')), set(['Azul','Amarelo']))
    
    def test_cor_nenhuma(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['cores'] = []
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('cores'), [])
        data['cores'] = ['Laranja']
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('cores'), ['Laranja'])


class UnauthorizedAPITestCase(ReadAPITestCase, BaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ErrorAPITestCase(WriteAPITestCase, BaseAPITestCase):

    update_data = {
        'nome': ''
    }

    def build_instance(self, **kwargs):
        instance = self.model_factory.build()
        instance.nome = ""
        instance.uf = None
        return instance

    def create_intance(self, **kwargs):
        aluguel = AluguelFactory.create()
        return aluguel.cliente

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("nome"), [error_messages['nome_required']])
        self.assertEqual(
            response.data.get("uf"), [error_messages['uf_required']])

    def assert_update(self, response):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("nome"), [error_messages['nome_required']])

    def assert_delete(self, response, id):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, [error_messages['alugueis_empty']])

    def test_desativar_error(self):
        pass  # TODO com itens alugados ou reservados


class ModelAPIExtraTestCase(GeneticModelAPITestCase, BaseAPITestCase):

    def test_filter_search(self):
        instance_nome = self.create_intance()
        instance_nome.nome = "Teste 12345"
        instance_nome.save()
        self.create_intance()
        url = self.get_list_url()
        response = self.client.get(url, {'search': '1234'})
        self.assertEqual(response.data.get('count'), 1)

    def test_delete_cliente_com_cores(self):
        instance = self.create_intance()
        instance.set_cores(['Azul', 'Amarelo'])
        url = self.get_detail_url(instance)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Cliente.objects.filter(id=instance.id).exists())


class ModelAPIActionsPostTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_anunciante(self):
        instance = self.create_intance()
        url = reverse('cliente-anunciante', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        nome = instance.nome
        instance.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('is_anunciante'))
        self.assertTrue(instance.is_anunciante)
        self.assertEqual(instance.nome, nome)


class ModelAPIActionsGetTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_alugueis(self):
        aluguel = AluguelFactory.create()
        instance = aluguel.cliente

        url = reverse('cliente-alugueis', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
