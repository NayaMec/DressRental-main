from rest_framework.test import APITestCase
from rest_framework import status
from freezegun import freeze_time

from django.urls import reverse

from common.utils import AutoAPITestCase, ReadAPITestCase, GeneticModelAPITestCase

from aluguel.factories import AluguelFactory

from .models import Item
from .factories import (ItemFactory, VestidoCurtoFactory,
                        VestidoLongoFactory, AcessorioFactory, teste_image)
from .serializers import ItemSerializer


class BaseAPITestCase(APITestCase):
    model_class = Item
    model_factory = ItemFactory
    serializer_class = ItemSerializer
    base_url = 'item'
    username = 'item'
    permissions = []
    basic_create_attributes = [
        'anunciante', 'referencia', 'tipo_item', 'valor_aluguel', 'valor_caucao']
    create_data = {
        'url': teste_image()
    }
    basic_validate_data = {
        'url': '/static/img/item/default.png',
        'url_thumbnail': '/static/img/item/default.png',
        'ativo': True,
    }
    full_validate_data = {
        'url': '/media/Uf6BdFnvQe/item/1/20200102000000.jpg',
        'url_thumbnail': '/media/0OlI5tZsGD/item/1/20200102000000small.jpg',
    }
    detail_attributes = [
        'id', 'referencia', 'ativo', 'valor_aluguel',
        'url', 'url_thumbnail', 'valor_caucao', 'descricao',
        'marca', 'anunciante', 'data_entrada', 'tipo_item',
        'tamanho', 'anunciante_nome', 'is_alugado', 'is_lavanderia',
        'valor_lavanderia', 'size'
    ]
    update_data = {
        'descricao': 'teste',
    }


class VestidoLongoAPITestCase(AutoAPITestCase, BaseAPITestCase):
    model_factory = VestidoLongoFactory


class VestidoCurtoAPITestCase(AutoAPITestCase, BaseAPITestCase):
    model_factory = VestidoCurtoFactory


class AcessorioAPITestCase(AutoAPITestCase, BaseAPITestCase):
    model_factory = AcessorioFactory

    update_data = {
        'url': teste_image()
    }

    def assert_update(self, response):
        self.assertEqual(response.status_code,
                         status.HTTP_200_OK, str(response.data))
        self.assertEqual(response.data.get('url'),
                         '/media/54SgQBokTF/item/1/20200103000000.jpg')
        self.assertEqual(response.data.get('url_thumbnail'),
                         '/media/8cR7QbRdgo/item/1/20200103000000small.jpg')


class ModelAPIActionsGetTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    @freeze_time('2019-01-01')
    def test_reservas(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.item
        url = reverse('item-reservas', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 1)
    
    @freeze_time('2020-02-02')
    def test_historico(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.item
        url = reverse('item-historico', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 1)
    
    @freeze_time('2020-02-02')
    def test_lavanderias(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.item
        url = reverse('item-lavanderias', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 1)
    
    def test_tamanhos(self):
        self.create_intance(tamanho="M")
        self.create_intance(tamanho="P")
        url = reverse('item-tamanhos')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(response.data), set(['M', 'P']))
    
    def test_total(self):
        self.create_intance()
        self.create_intance()
        self.create_intance()
        url = reverse('item-total')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('anunciantes'), 2)
        self.assertEqual(response.data.get('DressRental'), 1)
    

class ModelAPIActionsPostTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_ativar(self):
        instance = self.create_intance(ativo=False)
        url = reverse('item-ativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('ativo'))

    def test_desativar(self):
        instance = self.create_intance()
        url = reverse('item-desativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data.get('ativo'))

class ModelAPIActionsPostErrorTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_ativar_inativo(self):
        instance = self.create_intance(ativo=False)
        instance.anunciante.ativo = False
        instance.anunciante.save()
        url = reverse('item-ativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(response.data, ['Não é possível ativar o item, pois a anunciante está desativada.'])

    @freeze_time('2020-01-02')
    def test_desativar_alugado(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.item
        url = reverse('item-desativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(response.data, ['Não é possível desativar o item, pois ele está alugado.'])
    
    @freeze_time('2019-01-01')
    def test_desativar_reservado(self):
        aluguel = AluguelFactory.create()
        aluguel_item = aluguel.aluguel_itens.first()
        instance = aluguel_item.item
        url = reverse('item-desativar', kwargs={'pk': instance.id})
        data = {}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(response.data, ['Não é possível desativar o item, pois ele está reservado.'])


class ModelAPIActionsFilterTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def create_many(self):
        VestidoLongoFactory.create(referencia="AAA", marca="BBB", tamanho="34", valor_aluguel=500)
        VestidoLongoFactory.create(referencia="BBB", tamanho="34", valor_aluguel=1000)
        VestidoCurtoFactory.create(referencia="CCC", descricao="BBB", valor_aluguel=2000)
        AcessorioFactory.create(referencia="DDD", marca="BBB")
        AcessorioFactory.create(referencia="EEE")
        VestidoLongoFactory.create(referencia="FFF", ativo=0)

    def test_filter_ativo(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 5)

    def test_filter_search(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'search': 'BBB'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 4)
    
    def test_filter_search_acessorio(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'search': 'BBB', 'tipo': 'ACESSORIO'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 0)
    
    def test_filter_inativos(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'tipo': 'INATIVOS'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
    
    def test_filter_longos(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'tipo': 'VESTIDO_LONGO'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 2)
    
    def test_filter_curtos(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'tipo': 'VESTIDO_CURTO'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
    
    def test_filter_acessorios(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'tipo': 'ACESSORIO'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 2)
    
    def test_filter_lavanderia(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'lavanderia': True})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 3)
    
    def test_filter_lavanderia_false(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'lavanderia': False})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 5)

    def test_filter_valor(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'valor_limite': 1000})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 2)

    def test_filter_tamanho(self):
        self.create_many()
        url = self.get_list_url()
        response = self.client.get(url, {'tamanho': '34'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 2)

    def test_filter_data_inicio(self):
        AluguelFactory.create()
        url = self.get_list_url()
        response = self.client.get(url, {'data': '2020-01-01'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 0)
    
    def test_filter_data_meio(self):
        AluguelFactory.create()
        url = self.get_list_url()
        response = self.client.get(url, {'data': '2020-01-03'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 0)
    
    def test_filter_data_lavanderia(self):
        AluguelFactory.create()
        url = self.get_list_url()
        response = self.client.get(url, {'data': '2020-01-06'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 0)
    
    def test_filter_data_futura(self):
        AluguelFactory.create()
        url = self.get_list_url()
        response = self.client.get(url, {'data': '2021-01-01'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
    
    def test_filter_data_passado(self):
        AluguelFactory.create()
        url = self.get_list_url()
        response = self.client.get(url, {'data': '2019-01-01'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data.get('count'), 1)
    


class UnauthorizedAPITestCase(ReadAPITestCase, BaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

# TODO: casos de erros


class ErrorAPITestCase():
    """
    erro ao criar
    erro eu atualizar
    erro ao deletar alugueis
    erro ao deletar lavanderia
    erro ao desativar alugado
    erro ao desativar reservado
    """

# TODO: testar o is_disponivel separadamente