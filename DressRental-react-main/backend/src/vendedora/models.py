# OK
from django.db import models
from django.conf import settings
from django.contrib.auth.models import User, Group
from django.utils.text import slugify

from rest_framework.validators import ValidationError

from common.models import Pessoa
from common.manager import AutoIdManager

error_messages = {
    "nome_required": "Preencha o nome da pessoa.",
    "uf_required": "Preencha a UF da pessoa.",
    "alugueis_empty": "Antes de remover a vendedora, é necessário remover os aluguéis associados.",
}

# alter table Vendedora add column user_id int(11)


class Vendedora(Pessoa):
    pessoa = models.OneToOneField(Pessoa, models.DO_NOTHING, db_column='ID',
                                  primary_key=True, parent_link=True, related_name='vendedora')
    comissionavel = models.BooleanField(default=True)
    usuario = models.CharField(max_length=255, blank=True, null=True)
    senha = models.CharField(max_length=255, blank=True, null=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, models.SET_NULL, null=True, blank=True,
        db_column='user_id', related_name='vendedora')

    objects = AutoIdManager()

    class Meta:
        #managed = False
        db_table = 'Vendedora'
        ordering = ('nome',)

    def get_alugueis(self):
        return self.alugueis.order_by('-id')

    def do_apagar(self):
        if self.alugueis.count():
            raise ValidationError(error_messages["alugueis_empty"])
        keep_parents = self.is_anunciante() or self.is_cliente()
        self.delete(keep_parents=keep_parents)
    
    def save(self, *args, **kwargs):
        self.create_user()
        super().save(*args, **kwargs)
    
    def create_user(self, usable=False):
        if not (hasattr(self, 'user') and self.user): # pragma: no branch
            if self.usuario:
                username = self.usuario
            else:
                username = slugify(self.nome).replace('-', '.')
            #if not username:
            #    username = "vendedora"
            #if usable:
            #    password = username
            #else:
            password = None
            count = 2
            existing = User.objects.filter(username=username).first()
            if existing:
                while existing:
                    username = f"{username}{count}"
                    existing = User.objects.filter(username=username).first()
                    count += 1
            user = User.objects.create_user(username=username, password=password)
            group, _ = Group.objects.get_or_create(name='Vendedora')
            user.groups.add(group)
            self.user = user
    
    def get_user(self):
        # already on save
        #if not (hasattr(self, 'user') and self.user): # pragma: no branch
        #    self.create_user()
        #    self.save()
        return self.user
    
    def get_group(self):
        user = self.get_user()
        group = user.groups.first()
        return group.name if group else "Vendedora"
