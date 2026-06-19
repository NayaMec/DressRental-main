# pylint: disable=no-member
from datetime import datetime
import re
from unittest.mock import patch
from rest_framework.test import APITestCase
from rest_framework import status
from django.test.utils import override_settings
from django.core.files.storage import default_storage
from django.core import mail
from django.urls import reverse
from anymail.exceptions import AnymailError
from freezegun import freeze_time

from common.utils import AutoAPITestCase, ReadAPITestCase, GeneticModelAPITestCase
from common.factories import ConfiguracaoFactory
from common.contract_identity import PROHIBITED_CONTRACT_PATTERNS

from lavanderia.models import Lavanderia
from pagamento.models import PagamentoAnunciante

from .models import Aluguel, error_messages
from .factories import AluguelFactory, AluguelItemFactory, AcessorioFactory, VestidoLongoFactory, VestidoCurtoFactory
from .serializers import AluguelSerializer


def conta_lavanderias(aluguel):
    return Lavanderia.objects.filter(
        aluguel_item_lavanderia__aluguel_item__aluguel=aluguel
    ).count()

def conta_pagamentos_anunciante(aluguel):
    return PagamentoAnunciante.objects.filter(
        aluguel_item__aluguel=aluguel
    ).count()


class BaseAPITestCase(APITestCase):
    model_class = Aluguel
    model_factory = AluguelFactory
    serializer_class = AluguelSerializer
    base_url = 'aluguel'
    username = 'aluguel'
    permissions = []
    basic_create_attributes = ['cliente', 'vendedora', 'data_retirada',
                               'uf', 'data_devolucao', 'aluguel_itens', 'pagamentos_cliente']
    create_data = {
        "cliente": None,
        "vendedora": None,
        "data_reserva": None,
        "data_retirada": '2020-01-01',
        "data_devolucao": '2020-01-05',
        "tipo_evento": None,
        "papel_evento": None,
        "local_evento": "",
        "cidade": "",
        "uf": 'ES',
        "data_evento": None,
        "aluguel_itens": [
            {
                'item': None,
                'valor_negociado': '100.00',
                "aluguel_item_lavanderia": {
                    "valor": "100.00"
                }
            },
        ],
        "pagamentos_cliente": [
            {
                'valor': '100.00',
                'tipo': 'DINHEIRO',
                'data': '2020-01-02',
            },
            {
                'valor': '100.00',
                'tipo': 'DEPOSITO',
                'data': '2020-01-01',
            },
        ],

        "observacao": ""
    }
    basic_validate_data = {
    }
    full_validate_data = {
    }
    detail_attributes = [
        'id', 'data_evento', 'pagamentos_cliente',
        'has_contrato', 'observacao', 'cidade',
        'data_reserva', 'data_devolucao', 'cliente_nome',
        'tipo_evento', 'uf', 'papel_evento', 'data_retirada',
        'vendedora', 'local_evento', 'vendedora_nome',
        'cliente', 'aluguel_itens', 'status', 'has_lavanderias',
        'total_pagamentos_cliente', 'total_itens',
        'total_sem_lavanderia', 'total_cancelamento', 'is_atrasado',
    ]
    update_data = {
        "data_evento": '2020-01-03',
    }


class SimpleAPITestCase(AutoAPITestCase, BaseAPITestCase):
    def test_delete(self):
        instance = self.create_intance()
        lavanderias_anterior = conta_lavanderias(instance)
        pagamentos_anterior = conta_pagamentos_anunciante(instance)
        url = self.get_detail_url(instance)
        response = self.client.delete(url)
        lavanderias = conta_lavanderias(instance)
        pagamentos = conta_pagamentos_anunciante(instance)
        self.assert_delete(response, instance.id)
        self.assertGreater(lavanderias_anterior, 0)
        self.assertEqual(lavanderias, 0)
        self.assertGreater(pagamentos_anterior, 0)
        self.assertEqual(pagamentos, 0)


class UnauthorizedAPITestCase(ReadAPITestCase, BaseAPITestCase):
    username = ''

    def assert_list(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def assert_detail(self, response):
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


@override_settings(BASE_TEMPLATE='teste')
class AluguelAPIActionsPostTestCase(GeneticModelAPITestCase, BaseAPITestCase):

    @freeze_time('2019-01-01')
    def test_efetuar_retirada(self):
        instance = self.create_intance()
        url = reverse('aluguel-efetuar-retirada', kwargs={'pk': instance.id})
        data = {"pagamentos_cliente": [
            {
                "valor": "200.00",
                "tipo": "DEPOSITO",
                "data": "2020-01-02"
            },
            {
                "valor": "100.00",
                "tipo": "DINHEIRO",
                "data": "2020-01-01"
            }
        ]}
        status_anterior = instance.status
        response = self.client.post(url, data)
        self.assertEqual(status_anterior, 'RESERVA')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'ANDAMENTO')
        self.assertEqual(response.data.get('total_pagamentos_cliente'), '400.01')
        self.assertEqual(len(response.data.get('pagamentos_cliente')), 3)

    @freeze_time('2019-01-01')
    def test_efetuar_retirada_sem_pagamento(self):
        instance = self.create_intance()
        url = reverse('aluguel-efetuar-retirada', kwargs={'pk': instance.id})
        data = {}
        status_anterior = instance.status
        response = self.client.post(url, data)
        self.assertEqual(status_anterior, 'RESERVA')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'ANDAMENTO')
        self.assertEqual(response.data.get('total_pagamentos_cliente'), '100.01')
        self.assertEqual(len(response.data.get('pagamentos_cliente')), 1)

    @freeze_time('2020-01-02')
    def test_efetuar_devolucao(self):
        instance = self.create_intance()
        url = reverse('aluguel-efetuar-devolucao', kwargs={'pk': instance.id})
        data = {"enviar_email": True}
        status_anterior = instance.status
        response = self.client.post(url, data)
        self.assertEqual(len(mail.outbox), 3)
        self.assertEqual(status_anterior, 'ANDAMENTO')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'FINALIZADO')

    @freeze_time('2020-01-02')
    def test_efetuar_devolucao_sem_email(self):
        instance = self.create_intance()
        url = reverse('aluguel-efetuar-devolucao', kwargs={'pk': instance.id})
        data = {"enviar_email": False}
        status_anterior = instance.status
        response = self.client.post(url, data)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(status_anterior, 'ANDAMENTO')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'FINALIZADO')

    @freeze_time('2020-05-01')
    def test_cancelar(self):
        instance = self.create_intance()
        url = reverse('aluguel-cancelar', kwargs={'pk': instance.id})
        data = {"pagamentos_cliente": [
            {
                "valor": "100.00",
                "tipo": "DINHEIRO",
                "data": "2020-01-01"
            }
        ]}
        status_anterior = instance.status
        lavanderias_anterior = conta_lavanderias(instance)
        pagamentos_anterior = conta_pagamentos_anunciante(instance)

        response = self.client.post(url, data)

        lavanderias = conta_lavanderias(instance)
        pagamentos = conta_pagamentos_anunciante(instance)

        self.assertEqual(status_anterior, 'FINALIZADO')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'CANCELADO')
        self.assertGreater(lavanderias_anterior, 0)
        self.assertEqual(lavanderias, 0)
        self.assertGreater(pagamentos_anterior, 0)
        self.assertEqual(pagamentos_anterior, pagamentos)

    @freeze_time('2019-01-01')
    def test_update_cancelar(self):
        instance = self.create_intance()
        url = self.get_detail_url(instance)
        response = self.client.get(url)
        data = response.data
        data['status'] = 'CANCELADO'
        status_anterior = instance.status
        lavanderias_anterior = conta_lavanderias(instance)
        pagamentos_anterior = conta_pagamentos_anunciante(instance)

        response = self.client.put(url, data)

        lavanderias = conta_lavanderias(instance)
        pagamentos = conta_pagamentos_anunciante(instance)

        self.assertEqual(status_anterior, 'RESERVA')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('status'), 'CANCELADO')
        self.assertGreater(lavanderias_anterior, 0)
        self.assertEqual(lavanderias, 0)
        self.assertGreater(pagamentos_anterior, 0)
        self.assertEqual(pagamentos_anterior, pagamentos)

    def test_contrato(self):
        instance = self.create_intance()
        default_storage.delete(instance.get_contrato_path())

        url = reverse('aluguel-contrato', kwargs={'pk': instance.id})
        data = {
            "nacionalidade": "brasileira",
            "estado_civil": "solteira",
            "data": "2020-01-01"
        }

        contrato_anterior = instance.has_contrato()
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(contrato_anterior)
        self.assertTrue(response.data.get('has_contrato'))
        self.assertTrue(instance.has_contrato())
    
    @freeze_time('2020-01-01')
    def test_lavanderias(self):
        instance = self.create_intance()
        url = reverse('aluguel-lavanderias', kwargs={'pk': instance.id})
        data = self.client.get(url).data
        prev_status = data.get('lavanderias')[0].get('status')
        data.get('lavanderias')[0]['status'] = 'ANDAMENTO'
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotEquals(prev_status, response.data.get('lavanderias')[0].get('status'))


class AluguelAPIFilterTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def base_filter(self, aluguel_status):
        self.create_intance(status=aluguel_status)
        self.create_intance(status='RESERVA')
        self.create_intance(status='ANDAMENTO')
        self.create_intance(status='FINALIZADO')
        self.create_intance(status='CANCELADO')
        url = self.get_list_url()
        response = self.client.get(url, {'status': aluguel_status.lower()})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            all([o.get('status') == aluguel_status for o in response.data.get('results')]))

    def test_filter_reserva(self):
        self.base_filter('RESERVA')

    def test_filter_andamento(self):
        self.base_filter('ANDAMENTO')

    def test_filter_finalizado(self):
        self.base_filter('FINALIZADO')

    def test_filter_cancelado(self):
        self.base_filter('CANCELADO')

    def create_search_data(self):
        instance1 = self.create_intance()
        instance2 = self.create_intance()
        instance3 = self.create_intance()
        instance1.cliente.nome = "teste cliente"
        instance1.cliente.save()
        instance2.cliente.nome = "novo cliente"
        instance2.cliente.save()
        instance3.cliente.nome = "comid {0}".format(instance1.id)
        instance3.cliente.save()
        return instance1

    def test_search_nome(self):
        self.create_search_data()
        url = self.get_list_url()
        response = self.client.get(url, {'search': 'cliente'})
        self.assertEqual(response.data.get('count'), 2)

    def test_search_unico(self):
        self.create_search_data()
        url = self.get_list_url()
        response = self.client.get(url, {'search': 'teste'})
        self.assertEqual(response.data.get('count'), 1)

    def test_search_id(self):
        instance = self.create_search_data()
        url = self.get_list_url()
        response = self.client.get(url, {'search': str(instance.id)})
        self.assertEqual(response.data.get('count'), 2)



@override_settings(BASE_TEMPLATE='teste')
class AluguelAPIActionsGetTestCase(GeneticModelAPITestCase, BaseAPITestCase):
    def test_contrato_notfound(self):
        instance = self.create_intance()
        default_storage.delete(instance.get_contrato_path())
        url = reverse('aluguel-contrato', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_contrato(self):
        instance = self.create_intance()
        instance.create_contrato({
            "nacionalidade": "brasileira",
            "estado_civil": "solteira",
            "data": datetime(2020, 1, 1),
        })
        url = reverse('aluguel-contrato', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    @freeze_time('2019-12-30')
    def test_retiradas(self):
        self.create_intance()
        url = reverse('aluguel-retiradas')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 1)
    
    @freeze_time('2020-01-02')
    def test_devolucoes(self):
        self.create_intance()
        url = reverse('aluguel-devolucoes')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get('count'), 1)
    
    @freeze_time('2020-01-01')
    def test_lavanderias(self):
        instance = self.create_intance()
        url = reverse('aluguel-lavanderias', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data.get('lavanderias')), 2)
        self.assertSetEqual(set(response.data.get('lavanderias')[0].keys()),{
            'item_referencia', 'aluguel', 'data_fim', 'item',
            'data_inicio', 'is_atrasado', 'id', 'empresa',
            'valor', 'status'})


@override_settings(BASE_TEMPLATE='teste')
class AluguelContratoTestCase(APITestCase):

    def test_render_contrato(self):
        ConfiguracaoFactory.create()

        itens = [
            VestidoLongoFactory(__sequence=0),
            VestidoCurtoFactory(__sequence=0),
            AcessorioFactory(__sequence=0)
        ]
        instance = AluguelFactory.create(
            itens=itens,
            cliente__nome="Nome Cliente",
            cliente__rg="1234",
            cliente__cpf="858.125.190-05",
            cliente__data_nascimento=datetime(2020, 1, 1),
            cliente__telefone="(27) 3131-0000",
            cliente__celular="(27) 9.8888-7777",
            cliente__email="email@gmail.com",
            cliente__facebook="1234",
            cliente__profissao="Vendedora",
            cliente__empresa="Nenhuma",
            cliente__logradouro="",
            cliente__bairro="Sem Bairro",
            cliente__cidade="Vitória",
            cliente__uf="ES",
            cliente__cep="29060-180"
        )

        data = {
            "nacionalidade": "brasileira",
            "estado_civil": "solteira",
            "data": datetime(2020, 1, 1),
        }
        contrato_string = instance.render_contrato(data)

        contrato = """Contrato Aluguel Teste
            Nome Cliente
            858.125.190-05
            1234
            _____________________________
            Sem Bairro
            Vitória
            ES
            (27) 3131-0000
            brasileira
            solteira
            1 de janeiro de 2020

            REFVL0
            Vestido Longo
            100,01
            200,00
            100,00

            REFVC0

            100,01
            200,00
            50,00

            REFAC0
            Acessório
            100,01
            200,00
            -

            300,03
            600,00
            150,00
            01/01/2020
            05/01/2020
            """.replace(" " * 12, "")
        self.assertEqual(contrato_string, contrato)


@override_settings(BASE_TEMPLATE='saopaulo')
class AluguelContratoPortfolioIdentityTestCase(APITestCase):

    def test_render_contrato_uses_dressrental_portfolio_identity(self):
        ConfiguracaoFactory.create()
        instance = AluguelFactory.create()

        contrato_string = instance.render_contrato({
            "nacionalidade": "brasileira",
            "estado_civil": "solteira",
            "data": datetime(2026, 6, 19),
        })

        self.assertIn('DressRental Locação de Vestidos e Acessórios Ltda.', contrato_string)
        self.assertIn('12.345.678/0001-99', contrato_string)
        self.assertIn('Rua Benjamin Colla, 701', contrato_string)
        self.assertIn('Santo Antônio', contrato_string)
        self.assertIn('Campos Novos, SC', contrato_string)
        self.assertNotRegex(contrato_string, r'undefined|null|NaN')

        for pattern in PROHIBITED_CONTRACT_PATTERNS:
            self.assertIsNone(re.search(pattern, contrato_string, flags=re.IGNORECASE))


@override_settings(
    EMAIL_BACKEND='anymail.backends.test.EmailBackend',
    BASE_TEMPLATE='teste'
)
class AluguelItemActionsEmailTestCase(GeneticModelAPITestCase, APITestCase):
    username = 'mail'
    permissions = []
    send_to = 'test@mail.com'

    def test_send_email(self):

        instance = AluguelItemFactory.create(item__anunciante__email=self.send_to)

        url = reverse('aluguelitem-email', kwargs={'pk': instance.id})

        response = self.client.post(url)

        instance.refresh_from_db()

        self.assert_send_email(response, instance)

    def assert_send_email(self, response, instance):
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]

        self.assertEqual(message.to, [self.send_to])
        self.assertEqual(message.body, message.alternatives[0][0])
        self.assertEqual(message.body, '01/01/2020\n\n05/01/2020\n32,50')
        self.assertEqual(instance.email.id, '0')
        self.assertEqual(response.data.get('email_status'), None)


class AluguelItemActionsPagamentoTestCase(GeneticModelAPITestCase, APITestCase):
    username = 'pagamento'
    permissions = []

    dados_pagamento = {"pagamentos_anunciante": [
        {
            "valor": "200.00",
            "tipo": "DEPOSITO",
            "data": "2020-01-02"
        },
        {
            "valor": "100.00",
            "tipo": "DINHEIRO",
            "data": "2020-01-01"
        }
    ]}

    total_pagamento_anunciante = '300.00'

    def test_pagamentos_anunciante(self):
        instance = AluguelItemFactory.create(pagamentos_anunciante_size=0)
        url = reverse('aluguelitem-pagamentos-anunciante', kwargs={'pk': instance.id})
        response = self.client.post(url, self.dados_pagamento)
        self.assert_pagamentos_anunciante(response)

    def assert_pagamentos_anunciante(self, response):
        pagamentos_sem_id = [{k:p[k] for k in p if k != 'id'}
                             for p in response.data.get('pagamentos_anunciante')]
        self.assertEqual(
            pagamentos_sem_id,
            self.dados_pagamento.get('pagamentos_anunciante'))
        self.assertEqual(
            response.data.get('total_pagamento_anunciante'),
            self.total_pagamento_anunciante)


class AluguelItemActionsPagamentoGetTestCase(AluguelItemActionsPagamentoTestCase):
    dados_pagamento = {"pagamentos_anunciante": [
        {
            "valor": "100.01",
            "tipo": "DINHEIRO",
            "data": "2020-01-01"
        }
    ]}
    total_pagamento_anunciante = '100.01'

    def test_pagamentos_anunciante(self):
        instance = AluguelItemFactory.create()
        url = reverse('aluguelitem-pagamentos-anunciante', kwargs={'pk': instance.id})
        response = self.client.get(url)
        self.assert_pagamentos_anunciante(response)


class AluguelItemActionsEmailFailTestCase(AluguelItemActionsEmailTestCase):
    send_to = ''

    def assert_send_email(self, response, instance):
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(response.data, ['O email da anunciante é inválido.'])


class AluguelItemActionsEmailExceptionTestCase(GeneticModelAPITestCase, APITestCase):
    username = 'mail'
    permissions = []
    send_to = 'test@mail.com'

    @patch('aluguel.models.AluguelItem.send_email')
    def test_send_email(self, send_email):
        send_email.side_effect = AnymailError('Boom!')

        instance = AluguelItemFactory.create(item__anunciante__email=self.send_to)

        url = reverse('aluguelitem-email', kwargs={'pk': instance.id})

        response = self.client.post(url)

        instance.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, [error_messages['email_exception']])


class AluguelItemActionsPagamentoFailTestCase(AluguelItemActionsPagamentoTestCase):
    dados_pagamento = {"pagamentos_anunciante": [
        {
            "valor": "-100.00",
            "data": "2020-01-00"
        }
    ]}

    def assert_pagamentos_anunciante(self, response):
        self.assertEqual(
            response.data.get('pagamentos_anunciante'),
            [
                {
                    "valor": [
                        "Certifque-se de que este valor seja maior ou igual a 0.01."
                    ],
                    "tipo": [
                        "Este campo é obrigatório."
                    ],
                    "data": [
                        ("Formato inválido para data e hora. "
                         "Use um dos formatos a seguir: YYYY-MM-DD.")
                    ]
                }
            ]
        )

# TODO: aluguel update itens e pagamentos
