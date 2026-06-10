# pylint: disable=invalid-name, redefined-builtin, no-member
from datetime import datetime
from dateutil.relativedelta import relativedelta
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ObjectDoesNotExist
from django.urls import resolve
from django.http.response import FileResponse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.response import Response

from freezegun import freeze_time
from common.factories import ConfiguracaoFactory
from pprint import pprint
import os
import inspect

STATUS_NAME = {
    '200': 'success',
    '201': 'success',
    '204': 'success',
    '400': 'error',
    '401': 'error',
    '403': 'error',
    '404': 'error',
}

class MyAPIClient(APIClient):
    def generic(self, method, path, *args, **kwargs):
        response = super().generic(method, path, *args, **kwargs)
        status_code = response.status_code
        content_type = response.get('Content-Type', '')
        route = '/'+resolve(path).route.replace('$', '').replace('(?P<pk>[^/.]+)', '*')

        current_url = resolve(path).url_name
        content = b'""'
        extension = 'json'
        if content_type == 'application/json':
            content = response.content
            extension = 'json'
        if content_type == 'application/pdf':
            content = b''
            extension = 'pdf'
        
        status_name = STATUS_NAME.get(str(status_code), str(status_code))
        the_class = 'Generic'
        the_method = 'generic'
        for f in inspect.stack():
            if f.function.startswith('test_'):
                the_class = f[0].f_locals["self"].__class__.__name__.replace('TestCase', '')
                the_method = f[0].f_code.co_name.replace('test_', '').replace('_', '-')
        
        
        base_name, view_name = current_url.split("-", 1)
        method_name = method.lower()
        dir_path = f'output/fixtures/{status_name}/{base_name}'
        os.makedirs(dir_path, exist_ok=True)
        js_file = open('output/support/gen_commands.js', "a")

        base_command_name = f'{status_name}-{base_name}-{the_class}-{the_method}-{method_name}-{view_name}-{status_code}'

        alias_name = ''.join(w[:1].upper() + w[1:] if i else w for i, w in enumerate(base_command_name.split('-')))
        command_name = 'use' + ''.join(w[:1].upper() + w[1:] for i, w in enumerate(base_command_name.split('-'))) 
        
        filename = f'{dir_path}/{the_class}-{the_method}-{method_name}-{view_name}-{status_code}.{extension}'
        fixture_name = f'{status_name}/{base_name}/{the_class}-{the_method}-{method_name}-{view_name}-{status_code}.{extension}'
        file = open(filename, "wb")
        file.write(content)
        file.close()
        js_file.write(f"Cypress.Commands.add('{command_name}', () => {{ cy.intercept({{method: '{method}', pathname: '{route}'}}, {{statusCode: {status_code}, fixture: '{fixture_name}'}}).as('{alias_name}') }});\n")
        js_file.close()
        
        return response


class GeneticModelAPITestCase:
    client_class = MyAPIClient
    def setUp(self):
        ConfiguracaoFactory.create()
        if self.username:
            user = get_user_model().objects.create_user(
                username=self.username, email='test@test.com', password='test')
            for codename in self.permissions:
                permission = Permission.objects.get(codename=codename)
                user.user_permissions.add(permission)
            self.client.force_authenticate(user)

    def build_instance(self, **kwargs):
        instance = self.model_factory.create(**kwargs)
        instance.delete()
        return instance

    def create_intance(self, **kwargs):
        return self.model_factory.create(**kwargs)

    def get_list_url(self):
        return reverse('{0}-list'.format(self.base_url))

    def get_detail_url(self, instance):
        return reverse('{0}-detail'.format(self.base_url), kwargs={'pk': instance.id})

    def do_create(self, full=True):
        instance_memory = self.build_instance()
        data = {}
        if full:
            data.update(self.create_data)
        create_data = self.serializer_class(instance_memory).data
        for attr in self.basic_create_attributes:
            data[attr] = create_data[attr]
        url = self.get_list_url()
        return data, self.client.post(url, data)


class CreateTestMixin:

    def assert_create(self, response, data, extra):
        self.assertEqual(response.status_code,
                         status.HTTP_201_CREATED, str(response.data))
        filter_data = [(k, v) for (k, v) in data.items() if k not in extra]
        for key, value in filter_data:
            self.assertEqual(response.data.get(key), value)
        for key, value in extra.items():
            self.assertEqual(response.data.get(key), value)

    @freeze_time('2020-01-02')
    def test_create_basic(self):
        data, response = self.do_create(full=False)
        self.assert_create(response, data, self.basic_validate_data)

    @freeze_time('2020-01-02')
    def test_create_full(self):
        data, response = self.do_create(full=True)
        self.assert_create(response, data, self.full_validate_data)


class ListTestMixin:

    def test_list(self):
        for _ in range(10):
            self.create_intance()
        url = self.get_list_url()
        response = self.client.get(url)
        self.assert_list(response)

    def assert_list(self, response):
        self.assertGreaterEqual(response.data.get('count'), 1)


class DetailTestMixin:

    def test_detail(self):
        instance = self.create_intance()

        url = self.get_detail_url(instance)
        response = self.client.get(url)
        self.assert_detail(response)

    def assert_detail(self, response):
        self.assertSetEqual(set(response.data.keys()),
                            set(self.detail_attributes))


class DeteleTestMixin:
    def test_delete(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.delete(url)
        self.assert_delete(response, instance.id)

    def assert_delete(self, response, id):
        self.assertEqual(response.status_code,
                         status.HTTP_204_NO_CONTENT, str(response.data))
        self.assertRaises(ObjectDoesNotExist,
                          self.model_class.objects.get, id=id)


class UpdateTestMixin:
    @freeze_time('2020-01-03')
    def test_update(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        for key, value in self.update_data.items():
            data[key] = value
        response = self.client.put(url, data)
        self.assert_update(response)

    def assert_update(self, response):
        self.assertEqual(response.status_code,
                         status.HTTP_200_OK, str(response.data))
        for key, value in self.update_data.items():
            self.assertEqual(response.data.get(key), value)


class AutoAPITestCase(CreateTestMixin, ListTestMixin, DetailTestMixin, DeteleTestMixin,
                      UpdateTestMixin, GeneticModelAPITestCase):
    pass


class WriteAPITestCase(CreateTestMixin, DeteleTestMixin, UpdateTestMixin, GeneticModelAPITestCase):
    pass


class ReadAPITestCase(ListTestMixin, DetailTestMixin, GeneticModelAPITestCase):
    pass

def get_nome_mes(mes, ano):
    meses = {
        1: 'Janeiro',
        2: 'Fevereiro',
        3: 'Março',
        4: 'Abril',
        5: 'Maio',
        61: 'Junho',
        7: 'Julho',
        8: 'Agosto',
        9: 'Setembro',
        10: 'Outubro',
        11: 'Novembro',
        12: 'Dezembro',
    }
    return "{0} de {1}".format(meses.get(int(mes)), ano)

def filter_periodo(campo, mes, ano):
    inicio = datetime(ano, mes, 1)
    fim = inicio + relativedelta(months=+1)
    return {
        campo + '__gte': inicio,
        campo + '__lt': fim,
    }

from .views import get_path_hash