# pylint: disable=import-outside-toplevel
from django.db import models
from django.db.models.functions import Coalesce
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.template.loader import render_to_string
from django.conf import settings

from rest_framework.validators import ValidationError

from common.models import Pessoa, get_configuracoes
from common.manager import AutoIdManager
from common.pdfrender import PdfGenerator


error_messages = {
    "nome_required": "Preencha o nome da pessoa.",
    "numero_required": "Preencha o número da anunciante.",
    "numero_unique": "Já existe uma anunciante com o número indicado.",
    "uf_required": "Preencha a UF da pessoa.",
    "itens_empty": "Antes de remover a anunciante, é necessário remover seus itens.",
}


class Anunciante(Pessoa):
    pessoa = models.OneToOneField(Pessoa, models.DO_NOTHING, db_column='ID_PESSOA',
                                  primary_key=True, parent_link=True, related_name='anunciante')
    numero = models.IntegerField(
        db_column='NUMERO', unique=True, blank=True, null=True)
    ativo = models.BooleanField(db_column='ATIVO', default=True)

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'ANUNCIANTE'
        ordering = ('numero',)

    def do_ativar(self):
        self.ativo = True
        self.save()
        for item in self.itens.all():
            item.do_ativar()

    def do_desativar(self):
        for item in self.itens.all():
            item.do_desativar()
        self.ativo = False
        self.save()

    def do_apagar(self):
        if self.itens.count():
            raise ValidationError(error_messages['itens_empty'])
        keep_parents = self.is_cliente() or self.is_vendedora()
        self.delete(keep_parents=keep_parents)

    def get_itens_ativos(self):
        from item.models import Item
        return Item.objects.filter(ativo=1, anunciante=self)

    def get_alugueis_concretizados(self):
        from aluguel.models import AluguelItem
        aluguel_itens = AluguelItem.objects.filter(
            aluguel__status__in=('ANDAMENTO', 'FINALIZADO'), item__anunciante=self)
        aluguel_itens = aluguel_itens.annotate(
            total_pagamento_anunciante=Coalesce(
                models.Sum('pagamentos_anunciante__valor'), 0))
        return aluguel_itens

    def get_alugueis_concretizados_pagos(self):
        return self.get_alugueis_concretizados().exclude(pagamentos_anunciante=None).order_by('-aluguel__data_evento')

    def get_alugueis_concretizados_nao_pagos(self):
        return self.get_alugueis_concretizados().filter(pagamentos_anunciante=None).order_by('-aluguel__data_evento')

    def get_valor_total_recebido(self):
        return self.get_alugueis_concretizados_pagos().aggregate(
            valor_total=Coalesce(models.Sum('pagamentos_anunciante__valor'), 0))

    def get_valor_total_pendente(self):
        return self.get_alugueis_concretizados_nao_pagos().aggregate(
            valor_total=Coalesce(models.Sum('valor_previsto_anunciante'), 0))

    def is_DressRental(self):
        return self.numero == 1

    def get_template_contrato(self):
        return "anunciante/contrato_{0}.html".format(settings.BASE_TEMPLATE)

    def get_contrato_path(self):
        return 'contrato/contrato-anunciante/{0}/contrato-anunciante-{0}.pdf'.format(self.id)

    def has_contrato(self):
        return default_storage.exists(self.get_contrato_path())

    def get_contrato_content(self):
        return default_storage.open(self.get_contrato_path())

    def render_contrato(self, data):
        configuracao = get_configuracoes()

        context = {}
        context.update(data)
        context['anunciante'] = self

        context['percentual_anunciante'] = configuracao.percentual_anunciante

        context['percentual_locadora'] = 1 - configuracao.percentual_anunciante

        return render_to_string(self.get_template_contrato(), context)

    def create_contrato(self, data):
        rendered_string = self.render_contrato(data)
        generator = PdfGenerator(
            rendered_string,
            header_html=render_to_string('anunciante/header.html'))
        default_storage.save(
            self.get_contrato_path(),
            ContentFile(generator.render_pdf()))
