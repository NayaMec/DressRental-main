# pylint: disable=redefined-builtin
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from common.utils import AutoAPITestCase, WriteAPITestCase, ReadAPITestCase, GeneticModelAPITestCase
from freezegun import freeze_time

from aluguel.factories import AluguelFactory

from .models import Vendedora, error_messages
from .factories import VendedoraFactory
from .serializers import VendedoraSerializer


class BaseAPITestCase(APITestCase):
    model_class = Vendedora
    model_factory = VendedoraFactory
    serializer_class = VendedoraSerializer
    base_url = 'vendedora'
    username = 'vendedora'
    permissions = ['change_vendedora']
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
        "logradouro": "Rua Sem Nome",
        "bairro": "Sem Bairro",
        "cidade": "Vitória",
        "uf": "ES",
        "cep": "29060-180",
    }
    basic_validate_data = {
        "foto_url": "/static/img/pessoa/default.jpg",
    }
    full_validate_data = {
        'facebook_url': 'https://facebook.com/1234',
        'foto_url':  '//graph.facebook.com/1234/picture?width=100&height=100',
    }
    detail_attributes = [
        'id', 'nome', 'rg', 'cpf', 'data_nascimento', 'telefone',
        'celular', 'email', 'facebook', 'logradouro', 'bairro',
        'cidade', 'uf', 'cep', 'facebook_url', 'foto_url', 'user',
        'is_current_user', 'user_group', 'user_username',
    ]
    update_data = {
        'nome': 'Novo Nome'
    }


class SimpleAPITestCase(AutoAPITestCase, BaseAPITestCase):
    pass


class ForbidenAPITestCase(WriteAPITestCase, BaseAPITestCase):
    permissions = []

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def assert_update(self, response):
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def assert_delete(self, response, id):
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class UserReadSucessAPITestCase(ReadAPITestCase, BaseAPITestCase):
    def create_intance(self, **kwargs):
        user = User.objects.get(username='vendedora')
        if not Vendedora.objects.filter(user=user):
            return VendedoraFactory.create(user=user)
        return VendedoraFactory.create()
    permissions = []

class AdminReadSucessAPITestCase(ReadAPITestCase, BaseAPITestCase):
    pass


class UnauthorizedAPITestCase(ReadAPITestCase, BaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ErrorAPITestCase(WriteAPITestCase, BaseAPITestCase):
    update_data = {
        'nome': '',
    }

    def build_instance(self, **kwargs):
        instance = self.model_factory.build(**kwargs)
        instance.nome = ""
        instance.uf = None
        return instance

    def create_intance(self, **kwargs):
        aluguel = AluguelFactory.create()
        return aluguel.vendedora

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


class ModelAPIActionsGetTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_alugueis(self):
        aluguel = AluguelFactory.create()
        instance = aluguel.vendedora

        url = reverse('vendedora-alugueis', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
    
    @freeze_time('2020-01-01')
    def test_comissao(self):
        aluguel = AluguelFactory.create()
        instance = aluguel.vendedora

        url = reverse('vendedora-comissao', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('total').get('mes'), 'Janeiro de 2020')
        self.assertEqual(response.data.get('total').get('valor_previsto'), '7.50')

class ModelAPIActionsPostTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_senha(self):
        instance = VendedoraFactory.create(nome='Vendedora Senha')
        url = reverse('vendedora-senha', kwargs={'pk': instance.id})
        nova_senha = '12345678'
        dados = {
            'senha_atual': 'test',
            'senha_nova': nova_senha,
            'senha_confirma': nova_senha,
        }
        response = self.client.post(url, dados)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usuario = User.objects.get(vendedora=instance)
        self.assertTrue(usuario.check_password(nova_senha))
        self.assertEquals(usuario.username, 'vendedora.senha')
    
    def test_senha_vendedora(self):
        instance = VendedoraFactory.create(nome='Vendedora Senha')
        url = reverse('vendedora-senha', kwargs={'pk': instance.id})
        user = User.objects.get(vendedora=instance)
        user.set_password('vendedora.senha')
        user.save()
        self.client.force_authenticate(user)
        nova_senha = '12345678'
        dados = {
            'senha_atual': 'vendedora.senha',
            'senha_nova': nova_senha,
            'senha_confirma': nova_senha,
        }
        response = self.client.post(url, dados)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usuario = User.objects.get(vendedora=instance)
        self.assertTrue(usuario.check_password(nova_senha))
        self.assertEquals(usuario.username, 'vendedora.senha')
    
    def test_senha_usuario(self):
        instance = VendedoraFactory.create(nome='Vendedora Senha', usuario='usuario')
        url = reverse('vendedora-senha', kwargs={'pk': instance.id})
        nova_senha = '12345678'
        dados = {
            'senha_atual': 'test',
            'senha_nova': nova_senha,
            'senha_confirma': nova_senha,
        }
        response = self.client.post(url, dados)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usuario = User.objects.get(vendedora=instance)
        self.assertTrue(usuario.check_password(nova_senha))
        self.assertEquals(usuario.username, 'usuario')
    
    def test_senha_errada(self):
        instance = VendedoraFactory.create(nome='Vendedora Senha')
        url = reverse('vendedora-senha', kwargs={'pk': instance.id})
        nova_senha = '12345678'
        dados = {
            'senha_atual': 'vendedora.senhax',
            'senha_nova': nova_senha,
            'senha_confirma': nova_senha,
        }
        response = self.client.post(url, dados)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data.get('senha_atual'), ['Senha atual não confere'])
    
    def test_senha_diferente(self):
        instance = VendedoraFactory.create(nome='Vendedora Senha')
        url = reverse('vendedora-senha', kwargs={'pk': instance.id})
        nova_senha = '12345678'
        dados = {
            'senha_atual': 'test',
            'senha_nova': nova_senha,
            'senha_confirma': nova_senha + 'x',
        }
        response = self.client.post(url, dados)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data.get('senha_confirma'), ['As senhas não conferem'])
