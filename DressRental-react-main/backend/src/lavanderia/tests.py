# pylint: disable=redefined-builtin
from datetime import datetime
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from freezegun import freeze_time

from common.utils import (
    AutoAPITestCase, WriteAPITestCase,
    CreateTestMixin, UpdateTestMixin,
    ReadAPITestCase, GeneticModelAPITestCase)

from aluguel.factories import AluguelFactory

from .models import Lavanderia, EmpresaLavanderia, error_messages
from .factories import LavanderiaFactory, EmpresaLavanderiaFactory
from .serializers import EmpresaLavanderiaSerializer, LavanderiaSerializer


class EmpresaBaseAPITestCase(APITestCase):
    model_class = EmpresaLavanderia
    model_factory = EmpresaLavanderiaFactory
    serializer_class = EmpresaLavanderiaSerializer
    base_url = 'empresalavanderia'
    username = 'empresalavanderia'
    permissions = []
    basic_create_attributes = ['nome', ]
    create_data = {
        "nome": "Lavanderia",
    }
    basic_validate_data = {}
    full_validate_data = {}
    detail_attributes = [
        'id', 'nome', 'is_DressRental'
    ]
    update_data = {
        'nome': 'Novo Nome',
    }


class EmpresaSimpleAPITestCase(AutoAPITestCase, EmpresaBaseAPITestCase):
    def create_intance(self, **kwargs):
        # mais de uma empresa
        self.model_factory.create(**kwargs)
        instance = self.model_factory.create(**kwargs)
        return instance


class EmpresaUnauthorizedAPITestCase(ReadAPITestCase, EmpresaBaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class EmpresaErrorAPITestCase(WriteAPITestCase, EmpresaBaseAPITestCase):

    update_data = {
        'nome': ''
    }

    def build_instance(self, **kwargs):
        instance = self.model_factory.build()
        instance.nome = ""
        return instance

    def create_intance(self, **kwargs):
        instance, _ = self.model_class.objects.get_or_create(
            id=1, defaults={'nome': 'Nome'})
        return instance

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("nome"), [error_messages['nome_required']])

    def assert_update(self, response):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("nome"), [error_messages['nome_required']])

    def assert_delete(self, response, id):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, [error_messages['lavanderia_main']])

    def teste_delete_lavanderia(self):
        # mais de uma empresa
        self.model_factory.create()
        lavanderia = LavanderiaFactory.create()
        instance = lavanderia.empresa
        url = self.get_detail_url(instance)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, [error_messages['lavanderia_empty']])

##############################################################################


class LavanderiaBaseAPITestCase(APITestCase):
    model_class = Lavanderia
    model_factory = LavanderiaFactory
    serializer_class = LavanderiaSerializer
    base_url = 'lavanderia'
    username = 'lavanderia'
    permissions = []
    basic_create_attributes = ['item', 'data_inicio', 'data_fim']
    create_data = {}
    basic_validate_data = {}
    full_validate_data = {}
    detail_attributes = [
        'id', 'item', 'item_referencia', 'valor',
        'empresa', 'empresa_nome', 'data_inicio',
        'data_fim', 'status', 'aluguel', 'is_atrasado',
    ]
    update_data = {
        'data_inicio': '2020-01-02',
        'valor': '0.00',
    }


class LavanderiaSimpleAPITestCase(AutoAPITestCase, LavanderiaBaseAPITestCase):
    pass


class LavanderiaAluguelAPITestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):
    @freeze_time('2020-05-01')
    def test_detail(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.aluguel_item_lavanderia.lavanderia
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        self.assertEqual(response.data.get('aluguel'), aluguel.id)

class LavanderiaAPIActionsGetTestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):
    @freeze_time('2019-12-30')
    def test_indo(self):
        self.create_intance()
        self.create_intance()
        url = reverse('lavanderia-indo')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 2)

    @freeze_time('2020-01-03')
    def test_voltando(self):
        self.create_intance()
        self.create_intance()
        url = reverse('lavanderia-voltando')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 2)

class LavanderiaAPIActionsPostTestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):
    @freeze_time('2019-01-01')
    def test_ir(self):
        instance = self.create_intance()
        url = reverse('lavanderia-ir', kwargs={'pk': instance.id})
        data = {'empresa': instance.empresa.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'ANDAMENTO')

    @freeze_time('2020-01-02')
    def test_voltar(self):
        instance = self.create_intance()
        url = reverse('lavanderia-voltar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'FINALIZADO')


class LavanderiaAPIExtraTestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):
    def base_filter(self, lavanderia_status):
        self.create_intance(status=lavanderia_status)
        self.create_intance(status='AGENDADO')
        self.create_intance(status='ANDAMENTO')
        self.create_intance(status='FINALIZADO')
        url = self.get_list_url()
        response = self.client.get(url, {'status': lavanderia_status.lower()})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            all([o.get('status') == lavanderia_status for o in response.data.get('results')]))

    def test_filter_agendado(self):
        self.base_filter('AGENDADO')

    def test_filter_andamento(self):
        self.base_filter('ANDAMENTO')

    def test_filter_finalizado(self):
        self.base_filter('FINALIZADO')


class LavanderiaAPIHomeTestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):
    @freeze_time('2020-01-02')
    def base_filter(self, lavanderia_status, home=True):
        self.create_intance(status=lavanderia_status, data_inicio=datetime(2020, 2, 1),data_fim=datetime(2020, 2, 5))
        self.create_intance(status='AGENDADO')
        self.create_intance(status='ANDAMENTO')
        #self.create_intance(status='FINALIZADO')
        url = self.get_list_url()
        response = self.client.get(url, {'status': lavanderia_status.lower(), 'home': home})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            all([o.get('status') == lavanderia_status for o in response.data.get('results')]))
        self.assertEqual(response.data.get('count'), 1)
        
    def test_filter_agendado(self):
        self.base_filter('AGENDADO')

    def test_filter_andamento(self):
        self.base_filter('ANDAMENTO')
    
    def test_filter_finalizado(self):
        self.base_filter('FINALIZADO')
    
    def test_filter_not_home(self):
        self.base_filter('FINALIZADO', False)

class LavanderiaUnauthorizedAPITestCase(ReadAPITestCase, LavanderiaBaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class LavanderiaErrorAPITestCase(CreateTestMixin, UpdateTestMixin, GeneticModelAPITestCase,
                                 LavanderiaBaseAPITestCase):

    update_data = {
        'empresa': None
    }

    def build_instance(self, **kwargs):
        instance = self.model_factory.create()
        instance.data_inicio = datetime(2020, 1, 6)
        instance.data_fim = datetime(2020, 1, 5)
        return instance

    def create_intance(self, **kwargs):
        duplicado = self.model_factory.create()
        instance = self.model_factory.create()
        instance.item = duplicado.item
        instance.save()
        return instance

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("data_fim"), [error_messages['data_fim_greater']])

    def assert_update(self, response):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get('item').get('tipo'), 'conflito_lavanderia')


class LavanderiaStatusTestCase(GeneticModelAPITestCase, LavanderiaBaseAPITestCase):

    @freeze_time("2019-01-01")
    def test_stantus_agendado(self):
        #mock_get_data_atual.return_value = datetime(2019, 1, 1)
        _, response = self.do_create(full=False)
        self.assertEqual(response.data.get('status'), 'AGENDADO')

    @freeze_time("2020-01-02")
    def test_stantus_andamento(self):
        #mock_get_data_atual.return_value = datetime(2020, 1, 2)
        _, response = self.do_create(full=False)
        self.assertEqual(response.data.get('status'), 'ANDAMENTO')

    @freeze_time("2020-01-20")
    def test_stantus_finalizado(self):
        #mock_get_data_atual.return_value = datetime(2020, 1, 20)
        _, response = self.do_create(full=False)
        self.assertEqual(response.data.get('status'), 'FINALIZADO')
