from django.db import models

from aluguel.models import Aluguel, AluguelItem
from common.enums import (
    TIPO_PAGAMENTO_ANUNCIANTE,
    TIPO_PAGAMENTO_CLIENTE)


class PagamentoAnunciante(models.Model):
    # FIXME ALTER TABLE PAGAMENTO_ANUNCIANTE ADD UID BIGINT(20) NOT NULL AUTO_INCREMENT KEY
    id = models.BigAutoField(db_column='UID', primary_key=True)
    # Field name made lowercase.
    aluguel_item = models.ForeignKey(
        AluguelItem, models.CASCADE, db_column='ID_ALUGUELITEM',
        related_name='pagamentos_anunciante')
    # Field name made lowercase.
    valor = models.DecimalField(
        db_column='VALOR', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    tipo = models.CharField(choices=TIPO_PAGAMENTO_ANUNCIANTE,
                            db_column='TIPO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data = models.DateTimeField(db_column='DATA', blank=True, null=True)

    class Meta:
        #managed = False
        db_table = 'PAGAMENTO_ANUNCIANTE'


class PagamentoCliente(models.Model):
    # FIXME ALTER TABLE PAGAMENTO_CLIENTE ADD UID BIGINT(20) NOT NULL AUTO_INCREMENT KEY
    id = models.BigAutoField(db_column='UID', primary_key=True)
    # Field name made lowercase.
    aluguel = models.ForeignKey(
        Aluguel, models.CASCADE, db_column='ID_ALUGUEL', related_name='pagamentos_cliente')
    # Field name made lowercase.
    valor = models.DecimalField(
        db_column='VALOR', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    tipo = models.CharField(choices=TIPO_PAGAMENTO_CLIENTE,
                            db_column='TIPO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data = models.DateTimeField(db_column='DATA', blank=True, null=True)

    class Meta:
        #managed = False
        db_table = 'PAGAMENTO_CLIENTE'
