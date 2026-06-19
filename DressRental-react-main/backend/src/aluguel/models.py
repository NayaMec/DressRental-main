# pylint: disable=signature-differs, no-member
from datetime import datetime, timedelta
from decimal import Decimal
from functools import cached_property

from django.db import models
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils import timezone

import weasyprint

from cliente.models import Cliente
from vendedora.models import Vendedora
from item.models import ItemBase
from lavanderia.models import Lavanderia
from mensagem.models import MailMessage

from common.models import get_configuracoes
from common.manager import AutoIdManager
from common.pdfrender import PdfGenerator
from common.contract_identity import (
    get_contract_logo,
    sanitize_contract_template_data,
    validate_no_legacy_identity,
)
from common.enums import (
    UFS,
    STATUS_ALUGUEL,
    TIPO_EVENTO,
    PEPEL_EVENTO
)


error_messages = {
    'email_exception': 'Erro no serviço de email.'
}


class Aluguel(models.Model):  # OK
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    status = models.CharField(choices=STATUS_ALUGUEL,
                              db_column='STATUS', max_length=255)
    cliente = models.ForeignKey(
        Cliente, models.DO_NOTHING, db_column='ID_PESSOA', related_name='alugueis')
    vendedora = models.ForeignKey(
        Vendedora, models.DO_NOTHING, db_column='ID_VENDEDORA', related_name='alugueis')
    data_retirada = models.DateTimeField(
        db_column='DATA_RETIRADA', blank=True, null=True)
    data_devolucao = models.DateTimeField(
        db_column='DATA_DEVOLUCAO', blank=True, null=True)
    data_reserva = models.DateTimeField(
        db_column='DATA_RESERVA', blank=True, null=True)
    tipo_evento = models.CharField(
        choices=TIPO_EVENTO, db_column='TIPO_EVENTO', max_length=255, blank=True, null=True)
    papel_evento = models.CharField(
        choices=PEPEL_EVENTO, db_column='PAPEL_EVENTO', max_length=255, blank=True, null=True)
    data_evento = models.DateTimeField(
        db_column='DATA_EVENTO', blank=True, null=True)
    local_evento = models.CharField(
        db_column='LOCAL_EVENTO', max_length=255, blank=True, null=True)
    cidade = models.CharField(
        db_column='E_CIDADE', max_length=255, blank=True, null=True)
    uf = models.CharField(
        choices=UFS, db_column='E_UF', max_length=255, blank=True, null=True)
    observacao = models.CharField(
        db_column='OBSERVACAO', max_length=255, blank=True, null=True)

    objects = AutoIdManager()

    class Meta:
        db_table = 'ALUGUEL'
        ordering = ('-id',)

    def save(self, *args, **kwargs):
        if not self.status:
            self.status = self.get_status_previsto()
        return super().save(*args, **kwargs)

    def get_status_previsto(self):
        data_atual = datetime.now()
        if data_atual < self.data_retirada:
            return 'RESERVA'
        if data_atual >= self.data_devolucao:
            return 'FINALIZADO'
        return 'ANDAMENTO'

    @property
    def valor_negociado(self):
        valor = AluguelItem.objects.filter(
            aluguel=self).aggregate(total=models.Sum('valor_negociado'))
        return valor.get('total') or Decimal('0.00')

    @property
    def valor_caucao(self):
        valor = AluguelItem.objects.filter(
            aluguel=self).aggregate(total=models.Sum('item__valor_caucao'))
        return valor.get('total') or Decimal('0.00')

    @property
    def valor_lavanderia(self):
        valor = AluguelItemLavanderia.objects.filter(
            aluguel_item__aluguel=self).aggregate(total=models.Sum('valor'))
        return valor.get('total') or Decimal('0.00')

    @property
    def total_pagamentos_cliente(self):
        valor = self.pagamentos_cliente.aggregate(total=models.Sum('valor'))
        return valor.get('total') or Decimal('0.00')


    def get_template_contrato(self):
        return "aluguel/contrato_{0}.html".format(settings.BASE_TEMPLATE)

    def get_contrato_path(self):
        return 'contrato/contrato-locacao-dressrental/{0}/contrato-locacao-dressrental-{0}.pdf'.format(self.id)

    def has_contrato(self):
        return default_storage.exists(self.get_contrato_path())

    def has_lavanderias(self):
        return Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        ).count() > 0

    def get_contrato_content(self):
        return default_storage.open(self.get_contrato_path())

    def render_contrato(self, data):
        context = {}
        context.update(sanitize_contract_template_data(data))
        context['aluguel'] = self
        context['contract_logo'] = get_contract_logo()
        rendered = render_to_string(self.get_template_contrato(), context)
        validate_no_legacy_identity(rendered)
        return rendered

    def create_contrato(self, data):
        rendered_string = self.render_contrato(data)
        header_html = render_to_string(
            'aluguel/header.html',
            {'contract_logo': get_contract_logo()}
        )
        validate_no_legacy_identity(header_html)
        generator = PdfGenerator(
            rendered_string,
            side_margin=0,
            header_html=header_html)
        default_storage.save(
            self.get_contrato_path(),
            ContentFile(generator.render_pdf()))

    def efetuar_retirada(self, dados):
        pagamentos = dados.get('pagamentos_cliente') or []
        for pagamento in pagamentos:
            self.pagamentos_cliente.create(
                data=pagamento.get('data'),
                valor=pagamento.get('valor'),
                tipo=pagamento.get('tipo'),
            )
        self.status = 'ANDAMENTO'
        self.save()

    def efetuar_devolucao(self, dados):
        enviar_email = dados.get('enviar_email')
        if enviar_email:
            for aluguel_item in self.aluguel_itens.all():
                aluguel_item.send_email()
        self.status = 'FINALIZADO'
        self.save()

    def cancelar(self, dados):
        pagamentos_cliente = dados.get('pagamentos_cliente') or []
        self.status = 'CANCELADO'

        queryset = self.pagamentos_cliente
        atual = set(queryset.values_list('id', flat=True))
        salvo = {item.get('id') for item in pagamentos_cliente if item.get('id')}
        queryset.filter(id__in=(atual - salvo)).delete()

        novos = [item for item in pagamentos_cliente if not item.get('id')]

        for pagamento in novos:
            queryset.create(
                valor=pagamento.get('valor'),
                tipo=pagamento.get('tipo'),
                data=pagamento.get('data'),
            )

        self.save()
        self.cancelar_lavanderias()

    def cancelar_lavanderias(self):
        for aluguel_item in self.aluguel_itens.all():
            aluguel_item.cancelar()

    def do_apagar(self):
        return self.delete()

    def is_cancelado(self):
        return self.status == 'CANCELADO'

    def is_atrasado(self):
        if self.status == 'RESERVA':
            return self.data_retirada < timezone.now()
        if self.status == 'ANDAMENTO':
            return self.data_devolucao < timezone.now()
        return False

    @property
    def duracao(self):
        return (self.data_devolucao - self.data_retirada).days + 1

    @property
    def total_itens(self):
        valor_itens = self.aluguel_itens.aggregate(
            total=models.Sum('valor_negociado'))
        valor_lavanderias = Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        ).aggregate(total=models.Sum('valor'))

        valor_itens = valor_itens.get('total') or Decimal('0.00')
        valor_lavanderias = valor_lavanderias.get('total') or Decimal('0.00')

        return valor_itens + valor_lavanderias
    
    @cached_property
    def total_previsto_cliente(self):
        valor_itens = self.aluguel_itens.aggregate(
            total=models.Sum('valor_previsto_cliente'))
        valor_lavanderias = Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        ).aggregate(total=models.Sum('valor'))

        valor_itens = valor_itens.get('total') or Decimal('0.00')
        valor_lavanderias = valor_lavanderias.get('total') or Decimal('0.00')

        return valor_itens + valor_lavanderias
    
    @cached_property
    def total_previsto_lavanderia(self):
        valor_lavanderias = Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        #).exclude(aluguel_item_lavanderia__lavanderia__empresa=None
        ).exclude(aluguel_item_lavanderia__lavanderia__empresa__id=1
        ).aggregate(total=models.Sum('valor'))

        return valor_lavanderias.get('total') or Decimal('0.00')
    
    @cached_property
    def total_lavanderia(self):
        valor_lavanderias = Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        ).aggregate(total=models.Sum('valor'))

        return valor_lavanderias.get('total') or Decimal('0.00')

    @cached_property
    def total_previsto_vendedora(self):
        valor = self.aluguel_itens.aggregate(
            total=models.Sum('valor_previsto_vendedora'))
        valor = valor.get('total') or Decimal('0.00')
        return valor
    
    @cached_property
    def total_previsto_anunciantes(self):
        valor = self.aluguel_itens.aggregate(
            total=models.Sum('valor_previsto_anunciante'))
        valor = valor.get('total') or Decimal('0.00')
        return valor
    
    @cached_property
    def total_caucao(self):
        valor = self.aluguel_itens.aggregate(
            total=models.Sum('item__valor_caucao'))
        valor = valor.get('total') or Decimal('0.00')
        return valor
    
    @cached_property
    def total_previsto_DressRental(self):
        return self.total_previsto_cliente - \
            self.total_previsto_anunciantes - \
            self.total_previsto_lavanderia - \
            self.total_previsto_vendedora

    @property
    def total_sem_lavanderia(self):
        valor_itens = self.aluguel_itens.aggregate(
            total=models.Sum('valor_negociado'))
        valor_itens = valor_itens.get('total') or Decimal('0.00')
        return valor_itens

    @property
    def total_cancelamento(self):
        cfg = get_configuracoes()
        return self.total_sem_lavanderia * cfg.percentual_reserva
    
    @property
    def lavanderias(self):
        return Lavanderia.objects.filter(
            aluguel_item_lavanderia__aluguel_item__aluguel=self
        )
    
    @property
    def nome_itens(self):
        nomes = self.aluguel_itens.all().values_list('item__referencia', flat=True)
        return ",".join(nomes)

class AluguelItem(models.Model):  # OK
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    aluguel = models.ForeignKey(
        Aluguel, models.CASCADE, db_column='ID_ALUGUEL', related_name='aluguel_itens')
    item = models.ForeignKey(ItemBase, models.DO_NOTHING,
                             db_column='ID_ITEM', related_name="alugueis")
    valor_negociado = models.DecimalField(
        db_column='VALOR_NEGOCIADO', max_digits=19, decimal_places=2, blank=True, null=True)
    valor_previsto_cliente = models.DecimalField(
        db_column='VALOR_PREVISTO_CLIENTE', max_digits=19, decimal_places=2)
    valor_previsto_anunciante = models.DecimalField(
        db_column='VALOR_PREVISTO_ANUNCIANTE', max_digits=19, decimal_places=2, blank=True,
        null=True)
    valor_previsto_vendedora = models.DecimalField(
        db_column='VALOR_PREVISTO_VENDEDORA', max_digits=19, decimal_places=2)
    email = models.OneToOneField(
        MailMessage, models.DO_NOTHING, db_column='ID_EMAIL', blank=True, null=True)

    objects = AutoIdManager()

    class Meta:
        db_table = 'ALUGUELITEM'
        ordering = ('id',)

    def save(self, *args, **kwargs):
        self.calcula_valores_previstos()
        return super().save(*args, **kwargs)

    def calcula_valores_previstos(self):
        cfg = get_configuracoes()
        if self.aluguel.is_cancelado():
            self.valor_previsto_cliente = cfg.percentual_reserva * self.valor_negociado
            self.valor_previsto_anunciante = Decimal('0.00')
            self.valor_previsto_vendedora = Decimal('0.00')
        else:
            self.valor_previsto_cliente = self.valor_negociado
            self.valor_previsto_anunciante = cfg.percentual_anunciante * self.valor_negociado
            self.valor_previsto_vendedora = cfg.percentual_vendedora * self.valor_negociado

    def cadastra_lavanderia(self, valor=None):
        # FIXME verificar conflitos de serializacao (data reserva conflitante)
        # FIXME separar o valor None do valor 0 para os casos se não ter lavanderia e de ela ser zero mesmo
        #if not valor:
        #    valor = self.item.valor_lavanderia
        if valor:
            if hasattr(self, 'aluguel_item_lavanderia'):
                lavanderia = self.aluguel_item_lavanderia
                lavanderia.item = self.item
                lavanderia.data_inicio = self.aluguel.data_devolucao + timedelta(days=1)
                lavanderia.data_fim = self.aluguel.data_devolucao + timedelta(days=3)
                lavanderia.valor = valor
                lavanderia.save()
                return lavanderia
            else:
                return AluguelItemLavanderia.objects.create(
                    aluguel_item=self,
                    item=self.item,
                    data_inicio=self.aluguel.data_devolucao + timedelta(days=1),
                    data_fim=self.aluguel.data_devolucao + timedelta(days=3),
                    valor=valor,
                )
        else:
            AluguelItemLavanderia.objects.filter(aluguel_item=self).delete()


    @property
    def anunciante_paga(self):
        return self.pagamentos_anunciante.count() > 0

    @property
    def has_lavanderia(self):
        return hasattr(self, 'aluguel_item_lavanderia')

    @property
    def valor_total(self):
        total = self.valor_negociado
        if hasattr(self, 'aluguel_item_lavanderia'):
            total += self.aluguel_item_lavanderia.valor
        return total
    
    @property
    def valor_lavanderia(self):
        if hasattr(self, 'aluguel_item_lavanderia'):
            return self.aluguel_item_lavanderia.valor

    @property
    def total_pagamento_anunciante(self):
        if hasattr(self, '_total_pagamento_anunciante'):
            return self._total_pagamento_anunciante
        else:
            valor = self.pagamentos_anunciante.aggregate(total=models.Sum('valor'))
            return valor.get('total') or Decimal('0.00')

    @total_pagamento_anunciante.setter
    def total_pagamento_anunciante(self, value):
        self._total_pagamento_anunciante = value

    def get_template_email_html(self):
        return "aluguel/email_{0}.html".format(settings.BASE_TEMPLATE)

    def get_template_email_text(self):
        return "aluguel/email_{0}.txt".format(settings.BASE_TEMPLATE)

    def send_email(self):
        para = self.item.anunciante.get_email(raise_exception=True)
        context = {
            'instance': self
        }
        template_text = self.get_template_email_text()
        template_html = self.get_template_email_html()
        corpo_text = render_to_string(template_text, context)
        corpo_html = render_to_string(template_html, context)

        mensagem = EmailMultiAlternatives(
            subject="Notificação de Aluguel Concretizado",
            to=[para],
            body=corpo_text
        )
        mensagem.attach_alternative(corpo_html, "text/html")
        mensagem.metadata = {"aluguel_item": self.id}
        mensagem.send()
        self.refresh_from_db()

    def add_pagamentos_anunciante(self, dados):
        pagamentos = dados.get('pagamentos_anunciante') or []
        for pagamento in pagamentos:
            self.pagamentos_anunciante.create(
                data=pagamento.get('data'),
                valor=pagamento.get('valor'),
                tipo=pagamento.get('tipo'),
            )

    def cancelar(self):
        self.save()
        if hasattr(self, 'aluguel_item_lavanderia'):
            self.aluguel_item_lavanderia.lavanderia.delete()


class AluguelItemLavanderia(Lavanderia):
    lavanderia = models.OneToOneField(
        Lavanderia, models.CASCADE, db_column='ID_LAVANDERIA', primary_key=True, parent_link=True,
        related_name="aluguel_item_lavanderia")
    aluguel_item = models.OneToOneField(
        'AluguelItem', models.CASCADE, db_column='ID_ALUGUELITEM',
        related_name='aluguel_item_lavanderia')

    class Meta:
        db_table = 'ALUGUELITEM_LAVANDERIA'
        ordering = ('id',)
