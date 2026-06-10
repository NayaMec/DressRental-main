# pylint: disable=import-outside-toplevel, signature-differs
from django.db import models
from django.core.validators import validate_email
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.validators import ValidationError

from .manager import AutoIdManager
from .enums import UFS

error_messages = {
    'email_invalid': 'O email da anunciante é inválido.'
}


class Pessoa(models.Model):
    # Field name made lowercase.
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    # Field name made lowercase.
    nome = models.CharField(
        db_column='NOME', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    rg = models.CharField(db_column='RG', max_length=255,
                          blank=True, null=True)
    # Field name made lowercase.
    cpf = models.CharField(
        db_column='CPF', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data_nascimento = models.DateTimeField(
        db_column='DATA_NASCIMENTO', blank=True, null=True)
    # Field name made lowercase.
    telefone = models.CharField(
        db_column='TELEFONE', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    celular = models.CharField(
        db_column='CELULAR', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    email = models.CharField(
        db_column='EMAIL', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    facebook = models.CharField(
        db_column='FACEBOOK', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    profissao = models.CharField(
        db_column='PROFISSAO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    empresa = models.CharField(
        db_column='EMPRESA', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    data_criacao = models.DateTimeField(
        db_column='INSERT_DATE', blank=True, null=True, auto_now_add=True)
    # Field name made lowercase.
    logradouro = models.CharField(
        db_column='E_LOGRADOURO', max_length=255, blank=True, null=True)
    # Field name made lowercase.
    bairro = models.CharField(db_column='E_BAIRRO',
                              max_length=255, blank=True, null=True)
    # Field name made lowercase.
    cidade = models.CharField(db_column='E_CIDADE',
                              max_length=255, blank=True, null=True)
    # uf = models.CharField(choices=UFS, db_column='E_UF', max_length=255,
    #   blank=True, null=True)  # Field name made lowercase.
    # Field name made lowercase.
    uf = models.CharField(choices=UFS, db_column='E_UF',
                          max_length=255, default='ES')
    # Field name made lowercase.
    cep = models.CharField(
        db_column='E_CEP', max_length=255, blank=True, null=True)
    # foto_url = models.CharField(db_column='FOTO_URL', max_length=255,
    #   blank=True, null=True)  # Field name made lowercase.
    # Field name made lowercase.
    foto_url = models.CharField(
        db_column='FOTO_URL', max_length=255, default='/img/pessoa/default.jpg')

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'PESSOA'

    def get_data_dict(self, **kwargs):
        data = {}
        data.update(kwargs)
        for k in ['nome', 'rg', 'cpf', 'data_nascimento',
                  'telefone', 'celular', 'email', 'facebook',
                  'profissao', 'empresa', 'data_criacao', 'logradouro',
                  'bairro', 'cidade', 'uf', 'cep', 'foto_url'
                  ]:
            data[k] = getattr(self, k)
        return data

    def save(self, *args, **kwargs):
        if not self.facebook:
            self.foto_url = '/img/pessoa/default.jpg'
        else:
            self.foto_url = 'http://graph.facebook.com/{}/picture'.format(
                self.facebook)
        return super(Pessoa, self).save(*args, **kwargs)

    def do_virar_cliente(self):
        from cliente.models import Cliente
        defaults = self.get_data_dict()
        obj, _ = Cliente.objects.get_or_create(pessoa=self, defaults=defaults)
        return obj

    def do_virar_anunciante(self):
        from anunciante.models import Anunciante
        numero_max = Anunciante.objects.aggregate(models.Max('numero'))
        numero_next = (numero_max.get('numero__max') or 0) + 1
        defaults = self.get_data_dict(numero=numero_next)
        obj, _ = Anunciante.objects.get_or_create(
            pessoa=self, defaults=defaults)
        return obj

    def is_anunciante(self):
        return hasattr(self, 'anunciante')

    def is_cliente(self):
        return hasattr(self, 'cliente')

    def is_vendedora(self):
        return hasattr(self, 'vendedora')

    def get_foto_url(self, request=None):
        url = self.foto_url
        if url == '/img/pessoa/default.jpg':
            return '/static/img/pessoa/default.jpg'
        else:
            if 'http://' in url: # pragma: no branch
                url = url.replace('http://', '//')
            return '{0}?width=100&height=100'.format(url)

    def get_facebook_url(self):
        if self.facebook:
            return "https://facebook.com/{0}".format(self.facebook)

    def get_email(self, raise_exception=False):
        try:
            validate_email(self.email)
            return self.email
        except DjangoValidationError:
            if raise_exception: # pragma: no branch
                raise ValidationError(error_messages['email_invalid'])


    # def clean(self):
    #    errors = {}
    #    if not self.nome:
    #        errors['nome'] = "Nome invalido"
    #    if errors:
    #        raise ValidationError(errors)


# OK
class Configuracoes(models.Model):
    # Field name made lowercase.
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    # Field name made lowercase.
    lavagem_vc = models.DecimalField(
        db_column='LAVAGEM_VC', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    lavagem_vl = models.DecimalField(
        db_column='LAVAGEM_VL', max_digits=19, decimal_places=2, blank=True, null=True)
    # Field name made lowercase.
    percentual_anunciante = models.DecimalField(
        db_column='PERCENTUAL_ANUNCIANTE', max_digits=5, decimal_places=4, blank=True, null=True)
    # Field name made lowercase.
    percentual_vendedora = models.DecimalField(
        db_column='PERCENTUAL_VENDEDORA', max_digits=5, decimal_places=4, blank=True, null=True)
    # Field name made lowercase.
    percentual_reserva = models.DecimalField(
        db_column='PERCENTUAL_RESERVA', max_digits=5, decimal_places=4, blank=True, null=True)

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'CONFIGURACOES'


def get_configuracoes():
    return Configuracoes.objects.first()
