# pylint: disable=signature-differs
from django.db import models
from django.conf import settings
from rest_framework.validators import ValidationError

from common.manager import AutoIdManager
from common.models import get_configuracoes
from common.utils import get_path_hash
from anunciante.models import Anunciante

from .fields import ProcessedImageField
from .storage import FixPathFileSystemStorage


error_messages = {
    'anunciante_active': 'Não é possível ativar o item, pois a anunciante está desativada.',
    'aluguel_empty': 'Não é possível desativar o item, pois ele está alugado.',
    'reserva_empty': 'Não é possível desativar o item, pois ele está reservado.',
    'alugueis_empty': 'Antes de remover esse item, é necessário remover os aluguéis associados.',
    'lavanderia_empty': 'Antes de remover esse item, é necessário remover as '
                        'lavanderias associadas.',

    'item_active': 'O item está inativo',
    'aluguel_period': 'O item está alugado para esse período',
    'lavanderia_period': 'O item está na lavanderia nesse período',
}

TIPO_ITEM = (
    ('V', 'Vestido'),
    ('A', 'Acessório'),
)


TIPO_VESTIDO = (
    (0, 'Curto'),
    (1, 'Longo'),
)

# OK


class ItemBase(models.Model):
    # Field name made lowercase.
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    # Field name made lowercase.
    tipo = models.CharField(
        choices=TIPO_ITEM, db_column='TIPO', max_length=255)
    # Field name made lowercase.
    longo = models.IntegerField(
        choices=TIPO_VESTIDO, db_column='LONGO', blank=True, null=True)
    # Field name made lowercase.
    referencia = models.CharField(
        db_column='REFERENCIA', unique=True, max_length=255, blank=True, null=True)
    # Field name made lowercase.
    ativo = models.NullBooleanField(db_column='ATIVO', default=True)
    # Field name made lowercase.
    valor_aluguel = models.DecimalField(
        db_column='VALOR_ALUGUEL', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    valor_caucao = models.DecimalField(
        db_column='VALOR_CAUCAO', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    descricao = models.CharField(
        db_column='DESCRICAO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data_entrada = models.DateTimeField(
        db_column='DATA_ENTRADA', blank=True, null=True)
    # Field name made lowercase.
    anunciante = models.ForeignKey(
        Anunciante, models.DO_NOTHING, db_column='ID_PESSOA', related_name='itens')
    # Field name made lowercase.
    tamanho = models.CharField(
        db_column='TAMANHO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    marca = models.CharField(
        db_column='MARCA', max_length=255, blank=True, null=True)
    cor = models.CharField(
        db_column='COR', max_length=255, blank=True, null=True)
    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'ITEM'
        ordering = ('-id',)

    def do_ativar(self):
        if not self.anunciante.ativo:
            raise ValidationError(error_messages['anunciante_active'])
        self.ativo = True
        self.save()

    def do_desativar(self):
        if self.is_alugado:
            raise ValidationError(error_messages['aluguel_empty'])
        if self.is_reservado:
            raise ValidationError(error_messages['reserva_empty'])
        self.ativo = False
        self.save()

    def do_apagar(self):
        # FIXME validation
        self.delete()

    @property
    def tipo_item(self):
        if self.tipo == 'A':
            return "ACESSORIO"
        elif self.longo:
            return "VESTIDO_LONGO"
        else:
            return "VESTIDO_CURTO"

    @property
    def is_alugado(self):
        return self.alugueis.filter(
            aluguel__status='ANDAMENTO').count() > 0

    @property
    def is_reservado(self):
        return self.get_reservas().count() > 0

    def get_reservas(self):
        return self.alugueis.filter(aluguel__status='RESERVA').order_by('aluguel__data_reserva')

    def get_historico(self):
        return self.alugueis.filter(aluguel__status__in=('ANDAMENTO', 'FINALIZADO'))

    def get_lavanderias(self):
        return self.lavanderias.all()

    def get_alugueis_periodo(self, inicio, fim):
        return self.alugueis.filter(aluguel__data_retirada__lte=fim,
                                    aluguel__data_devolucao__gt=inicio)

    def get_lavanderias_periodo(self, inicio, fim):
        return self.lavanderias.filter(data_inicio__lte=fim, data_fim__gt=inicio)

    @property
    def valor_lavanderia(self):
        configuracoes = get_configuracoes()
        if self.tipo_item == "VESTIDO_LONGO":
            return configuracoes.lavagem_vl
        if self.tipo_item == "VESTIDO_CURTO":
            return configuracoes.lavagem_vc

    @property
    def is_lavanderia(self):
        return self.lavanderias.filter(
            status='ANDAMENTO').count() > 0

    def is_disponivel(self, inicio, fim, lavanderia=None, aluguel=None, raise_exception=False):
        #print("is_disponivel", self.id, inicio, fim, lavanderia, aluguel, raise_exception)
        try:
            alugueis = self.get_alugueis_periodo(inicio, fim)
            if aluguel:
                alugueis = alugueis.exclude(aluguel__id=aluguel)
            if alugueis:
                aluguel_id = alugueis.first().aluguel.id
                raise ValidationError({
                    'tipo': 'conflito_aluguel',
                    'item': self.id,
                    'referencia': self.referencia,
                    'id': aluguel_id})
            lavanderias = self.get_lavanderias_periodo(inicio, fim)
            if lavanderia:
                lavanderias = lavanderias.exclude(id=lavanderia)
            if lavanderias:
                #print("lavanderias", lavanderias, lavanderia, lavanderias.first().id)
                raise ValidationError({
                    'tipo': 'conflito_lavanderia',
                    'item': self.id,
                    'referencia': self.referencia,
                    'id': lavanderias.first().id})
        except ValidationError as exc:
            if raise_exception:
                raise ValidationError({raise_exception: exc.detail})
            else:
                return False
        return True


def image_directory_path(instance, filename):
    return 'upload/item/{0}/{1}'.format(instance.item_id, filename)


class Item(ItemBase):
    item = models.OneToOneField('ItemBase', models.CASCADE, db_column='ID_ITEM', parent_link=True,
                                primary_key=True, related_name='foto')  # Field name made lowercase.

    url = ProcessedImageField(db_column='URL', max_length=255, blank=True, null=True,
                              upload_to=image_directory_path, storage=FixPathFileSystemStorage())

    # Field name made lowercase.
    url_thumbnail = models.CharField(
        db_column='URL_THUMBNAIL', max_length=255, blank=True, null=True)

    # Field name made lowercase.
    position = models.IntegerField(db_column='POSITION', default=1)

    class Meta:
        #managed = False
        db_table = 'FOTO_ITEM'
        unique_together = (('item', 'position'),)

    def save(self, *args, **kwargs):
        if not str(self.url):
            self.url = '/img/item/default.png'
            self.url_thumbnail = '/img/item/default.png'

        return super().save(*args, **kwargs)
    
    @property
    def abs_url_thumbnail(self):
        url = self.url_thumbnail
        if url == "/img/item/default.png":
            url = '/static/img/item/default.png'
        if url and 'upload' in url:
            url = url.replace('/upload', '').replace('upload', '')
            url = '/media/' + get_path_hash(url) + url
        abs_url = 'https://'+settings.BASE_TEMPLATE + '-novo.DressRentaladmin.com' + url
        return abs_url
