# pylint: disable=no-member
from decimal import Decimal
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test.utils import override_settings
from django.conf import settings
from common.models import Configuracoes


defauls = dict(settings.REST_FRAMEWORK)
defauls['PAGE_SIZE'] = 2

@override_settings(REST_FRAMEWORK=defauls)
class PermissionAPIOKTestCase(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='test', email='test@test.com', password='test')
        permission = Permission.objects.get(codename='change_configuracoes')
        user.user_permissions.add(permission)
        Configuracoes.objects.create(
            lavagem_vc=Decimal(50),
            lavagem_vl=Decimal(100),
            percentual_anunciante=Decimal('0.325'),
            percentual_vendedora=Decimal('0.025'),
            percentual_reserva=Decimal('0.3'),
        )
        self.client.force_authenticate(user)

    def test_permission(self):
        url = reverse('permission-list')
        data = ['common.change_configuracoes']
        response = self.client.get(url)
        self.assertEqual(response.data, data)

    def test_configuracao_get(self):
        url = reverse('configuracoes-list')
        data = {
            'lavagem_vc': '50.00',
            'lavagem_vl': '100.00',
            'percentual_anunciante': '0.3250',
            'percentual_vendedora': '0.0250',
            'percentual_reserva': '0.3000'
        }
        response = self.client.get(url)
        self.assertEqual(response.data, data)

    def test_configuracao_set(self):
        url = reverse('configuracoes-list')
        data = {
            'lavagem_vc': '50.01',
            'lavagem_vl': '100.01',
            'percentual_anunciante': '0.3251',
            'percentual_vendedora': '0.0251',
            'percentual_reserva': '0.3001'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.data, data)


class PermissionAPIErrorTestCase(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='testfail', email='testfail@test.com', password='test')
        Configuracoes.objects.create(
            lavagem_vc=Decimal(50),
            lavagem_vl=Decimal(100),
            percentual_anunciante=Decimal('0.325'),
            percentual_vendedora=Decimal('0.025'),
            percentual_reserva=Decimal('0.3'),
        )
        self.client.force_authenticate(user)

    def test_permission_empty(self):
        url = reverse('permission-list')
        data = []
        response = self.client.get(url)
        self.assertEqual(response.data, data)

    def test_configuracao_get_forbiden(self):
        url = reverse('configuracoes-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_configuracao_set_forbiden(self):
        url = reverse('configuracoes-list')
        data = {
            'lavagem_vc': '50.01',
            'lavagem_vl': '100.01',
            'percentual_anunciante': '0.3251',
            'percentual_vendedora': '0.0251',
            'percentual_reserva': '0.3001'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

# TODO: testar backup zip, backup images

# pestar permission? (user can)
