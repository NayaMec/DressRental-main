# pylint: disable=invalid-name, signature-differs
from datetime import datetime
from django.db import models
from rest_framework.validators import ValidationError

from common.manager import AutoIdManager
from common.enums import STATUS_LAVANDERIA

from item.models import ItemBase


error_messages = {
    "nome_required": "Preencha o nome da empresa.",
    "lavanderia_main": "Não é possível apagar a lavanderia principal",
    "data_fim_greater": "A data de ida deve ser antes da data de volta.",
    "lavanderia_empty": "Não é possível apagar a empresa com lavanderias",
}

# OK


class EmpresaLavanderia(models.Model):
    # Field name made lowercase.
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    # Field name made lowercase.
    nome = models.CharField(
        db_column='NOME', max_length=255, blank=True, null=True)

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'EMPLAVANDERIA'
        ordering = ('id',)

    def is_DressRental(self):
        return self.id == 1

    def do_apagar(self):
        if self.is_DressRental():
            raise ValidationError(error_messages["lavanderia_main"])
        if self.lavanderias.count():
            raise ValidationError(error_messages["lavanderia_empty"])
        self.delete()

# OK


class Lavanderia(models.Model):
    # Field name made lowercase.
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    # Field name made lowercase.
    item = models.ForeignKey(ItemBase, models.DO_NOTHING,
                             db_column='ID_ITEM', related_name='lavanderias')
    # Field name made lowercase.
    status = models.CharField(
        choices=STATUS_LAVANDERIA, db_column='STATUS', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data_inicio = models.DateTimeField(
        db_column='DATA_INICIO', blank=True, null=True)
    # Field name made lowercase.
    data_fim = models.DateTimeField(
        db_column='DATA_FIM', blank=True, null=True)
    # Field name made lowercase.
    valor = models.DecimalField(
        db_column='VALOR', max_digits=19, decimal_places=2, blank=True, null=True)
    empresa = models.ForeignKey(
        EmpresaLavanderia, models.DO_NOTHING, db_column='ID_EMPRESA', blank=True, null=True,
        related_name="lavanderias")  # Field name made lowercase.

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'LAVANDERIA'
        ordering = ('-id',)

    def get_status_previsto(self):
        data_atual = datetime.now()
        if data_atual < self.data_inicio:
            return 'AGENDADO'
        elif data_atual >= self.data_fim:
            return 'FINALIZADO'
        else:
            return 'ANDAMENTO'

    def save(self, *args, **kwargs):
        if not self.status:
            self.status = self.get_status_previsto()
        if not self.valor:
            # FIXME valor do item?
            self.valor = 0
        return super().save(*args, **kwargs)

    def ir(self, empresa):
        self.empresa = empresa
        self.status = 'ANDAMENTO'
        self.save()

    def voltar(self):
        self.status = 'FINALIZADO'
        self.save()

    def is_atrasado(self):
        if self.status == 'AGENDADO':
            return self.data_inicio < datetime.now()
        if self.status == 'ANDAMENTO':
            return self.data_fim < datetime.now()
        return False
