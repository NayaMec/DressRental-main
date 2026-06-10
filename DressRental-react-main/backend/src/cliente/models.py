from django.db import models

from rest_framework.validators import ValidationError

from common.models import Pessoa
from common.manager import AutoIdManager

error_messages = {
    "nome_required": "Preencha o nome da pessoa.",
    "uf_required": "Preencha a UF da pessoa.",
    "alugueis_empty": "Antes de remover a cliente, é necessério remover os aluguéis associados.",
}


class Cliente(Pessoa):
    pessoa = models.OneToOneField(Pessoa, models.DO_NOTHING, db_column='ID_PESSOA',
                                  primary_key=True, parent_link=True, related_name='cliente')
    # id_pessoa = models.ForeignKey('Pessoa', models.DO_NOTHING, db_column='ID_PESSOA',
    #   primary_key=True)  # Field name made lowercase.
    # Field name made lowercase.
    altura = models.DecimalField(
        db_column='ALTURA', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    cor_cabelo = models.CharField(
        db_column='COR_CABELO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    tamanho_vestido = models.CharField(
        db_column='TAMANHO_VESTIDO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    tamanho_blusa = models.CharField(
        db_column='TAMANHO_BLUSA', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    tamanho_calca = models.CharField(
        db_column='TAMANHO_CALCA', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    tamanho_calcado = models.CharField(
        db_column='TAMANHO_CALCADO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    p_roupas_monocromaticas = models.NullBooleanField(
        db_column='P_ROUPAS_MONOCROMATICAS')
    # Field name made lowercase.
    p_roupas_estampadas = models.NullBooleanField(
        db_column='P_ROUPAS_ESTAMPADAS')
    # Field name made lowercase.
    p_marca_estilo = models.CharField(
        db_column='P_MARCA_ESTILO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    p_quem_indicou = models.CharField(
        db_column='P_QUEM_INDICOU', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    p_procura = models.CharField(
        db_column='P_PROCURA', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    p_encontrou = models.NullBooleanField(db_column='P_ENCONTROU')
    # Field name made lowercase.
    p_ja_alugou_roupas = models.NullBooleanField(
        db_column='P_JA_ALUGOU_ROUPAS')
    # Field name made lowercase.
    p_receber_atualizacoes = models.NullBooleanField(
        db_column='P_RECEBER_ATUALIZACOES')
    # Field name made lowercase.
    p_alugaria_pela_net = models.NullBooleanField(
        db_column='P_ALUGARIA_PELA_NET')
    # Field name made lowercase.
    p_sugestoes = models.CharField(
        db_column='P_SUGESTOES', max_length=255, blank=True, null=True)

    data_medida = models.DateTimeField(
        db_column='DATA_MEDIDA', blank=True, null=True)
    busto = models.CharField(
        db_column='BUSTO', max_length=255, blank=True, null=True)
    cintura = models.CharField(
        db_column='CINTURA', max_length=255, blank=True, null=True)
    quadril = models.CharField(
        db_column='QUADRIL', max_length=255, blank=True, null=True)
    ombro_chao = models.CharField(
        db_column='OMBRO_CHAO', max_length=255, blank=True, null=True)
    altura_salto = models.CharField(
        db_column='ALTURA_SALTO', max_length=255, blank=True, null=True)
    url_corpo_inteiro = models.URLField(
        db_column='URL_CORPO_INTEIRO', blank=True, null=True)

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'CLIENTE'
        ordering = ('nome',)

    def set_cores(self, cores): # pragma: no cover 
        cores_atuais = set(self.cores.values_list('cor', flat=True))
        cores_novas = set(cores)
        for cor in cores_atuais - cores_novas:
            self.cores.filter(cor=cor).delete()
        for cor in cores_novas - cores_atuais:
            self.cores.create(cor=cor)

    def get_alugueis(self):
        return self.alugueis.all()

    def do_apagar(self):
        if self.alugueis.count():
            raise ValidationError(error_messages["alugueis_empty"])
        keep_parents = self.is_anunciante() or self.is_vendedora()
        self.cores.all().delete()
        self.delete(keep_parents=keep_parents)


class PreferenciaCor(models.Model):
    # ALTER TABLE PREFERENCIA_COR ADD UID BIGINT(20) NOT NULL AUTO_INCREMENT KEY
    id = models.BigAutoField(db_column='UID', primary_key=True)
    # Field name made lowercase.
    cliente = models.ForeignKey(
        Cliente, models.DO_NOTHING, db_column='ID_PESSOA', related_name='cores')
    # Field name made lowercase.
    cor = models.CharField(
        db_column='COR', max_length=255, blank=True, null=True)

    class Meta:
        #managed = False
        db_table = 'PREFERENCIA_COR'

    def __str__(self):
        return self.cor
