from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from vendedora.models import Vendedora
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Permission, Group
from vendedora.models import Vendedora

APPS = [
    'common',
    'anunciante',
    'cliente',
    'vendedora',
    'item',

    'aluguel',

    'lavanderia',
    #'mensagem',
    #'pagamento',
]
ALL = [
    'aluguel.add_aluguel',
    'aluguel.change_aluguel',
    'aluguel.delete_aluguel',
    'aluguel.view_aluguel',
    #'aluguel.add_aluguelitem',
    #'aluguel.change_aluguelitem',
    #'aluguel.delete_aluguelitem',
    #'aluguel.view_aluguelitem',
    #'aluguel.add_aluguelitemlavanderia',
    #'aluguel.change_aluguelitemlavanderia',
    #'aluguel.delete_aluguelitemlavanderia',
    #'aluguel.view_aluguelitemlavanderia',
    'anunciante.add_anunciante',
    'anunciante.change_anunciante',
    'anunciante.delete_anunciante',
    'anunciante.view_anunciante',
    'cliente.add_cliente',
    'cliente.change_cliente',
    'cliente.delete_cliente',
    'cliente.view_cliente',
    #'cliente.add_preferenciacor',
    #'cliente.change_preferenciacor',
    #'cliente.delete_preferenciacor',
    #'cliente.view_preferenciacor',
    'common.add_configuracoes',
    'common.change_configuracoes',
    'common.delete_configuracoes',
    'common.view_configuracoes',
    #'common.add_pessoa',
    #'common.change_pessoa',
    #'common.delete_pessoa',
    #'common.view_pessoa',
    'item.add_item',
    'item.change_item',
    'item.delete_item',
    'item.view_item',
    #'item.add_itembase',
    #'item.change_itembase',
    #'item.delete_itembase',
    #'item.view_itembase',
    'lavanderia.add_empresalavanderia',
    'lavanderia.change_empresalavanderia',
    'lavanderia.delete_empresalavanderia',
    'lavanderia.view_empresalavanderia',
    'lavanderia.add_lavanderia',
    'lavanderia.change_lavanderia',
    'lavanderia.delete_lavanderia',
    'lavanderia.view_lavanderia',
    'vendedora.add_vendedora',
    'vendedora.change_vendedora',
    'vendedora.delete_vendedora',
    'vendedora.view_vendedora',
]

VENDEDORA = [
    'aluguel.add_aluguel',
    #'aluguel.change_aluguel',
    'aluguel.delete_aluguel',
    'aluguel.view_aluguel',
    #'aluguel.add_aluguelitem',
    #'aluguel.change_aluguelitem',
    #'aluguel.delete_aluguelitem',
    #'aluguel.view_aluguelitem',
    #'aluguel.add_aluguelitemlavanderia',
    #'aluguel.change_aluguelitemlavanderia',
    #'aluguel.delete_aluguelitemlavanderia',
    #'aluguel.view_aluguelitemlavanderia',
    'anunciante.add_anunciante',
    'anunciante.change_anunciante',
    #'anunciante.delete_anunciante',
    'anunciante.view_anunciante',
    'cliente.add_cliente',
    'cliente.change_cliente',
    #'cliente.delete_cliente',
    'cliente.view_cliente',
    #'cliente.add_preferenciacor',
    #'cliente.change_preferenciacor',
    #'cliente.delete_preferenciacor',
    #'cliente.view_preferenciacor',
    #'common.add_configuracoes',
    #'common.change_configuracoes',
    #'common.delete_configuracoes',
    #'common.view_configuracoes',
    #'common.add_pessoa',
    #'common.change_pessoa',
    #'common.delete_pessoa',
    #'common.view_pessoa',
    'item.add_item',
    'item.change_item',
    #'item.delete_item',
    'item.view_item',
    #'item.add_itembase',
    #'item.change_itembase',
    #'item.delete_itembase',
    #'item.view_itembase',
    #'lavanderia.add_empresalavanderia',
    #'lavanderia.change_empresalavanderia',
    #'lavanderia.delete_empresalavanderia',
    #'lavanderia.view_empresalavanderia',
    'lavanderia.add_lavanderia',
    'lavanderia.change_lavanderia',
    #'lavanderia.delete_lavanderia',
    'lavanderia.view_lavanderia',
    #'vendedora.add_vendedora',
    #'vendedora.change_vendedora',
    #'vendedora.delete_vendedora',
    #'vendedora.view_vendedora',
]

GERENTE = [
    'aluguel.add_aluguel',
    'aluguel.change_aluguel',
    'aluguel.delete_aluguel',
    'aluguel.view_aluguel',
    #'aluguel.add_aluguelitem',
    #'aluguel.change_aluguelitem',
    #'aluguel.delete_aluguelitem',
    #'aluguel.view_aluguelitem',
    #'aluguel.add_aluguelitemlavanderia',
    #'aluguel.change_aluguelitemlavanderia',
    #'aluguel.delete_aluguelitemlavanderia',
    #'aluguel.view_aluguelitemlavanderia',
    'anunciante.add_anunciante',
    'anunciante.change_anunciante',
    'anunciante.delete_anunciante',
    'anunciante.view_anunciante',
    'cliente.add_cliente',
    'cliente.change_cliente',
    'cliente.delete_cliente',
    'cliente.view_cliente',
    #'cliente.add_preferenciacor',
    #'cliente.change_preferenciacor',
    #'cliente.delete_preferenciacor',
    #'cliente.view_preferenciacor',
    #'common.add_configuracoes',
    #'common.change_configuracoes',
    #'common.delete_configuracoes',
    #'common.view_configuracoes',
    #'common.add_pessoa',
    #'common.change_pessoa',
    #'common.delete_pessoa',
    #'common.view_pessoa',
    'item.add_item',
    'item.change_item',
    'item.delete_item',
    'item.view_item',
    #'item.add_itembase',
    #'item.change_itembase',
    #'item.delete_itembase',
    #'item.view_itembase',
    #'lavanderia.add_empresalavanderia',
    #'lavanderia.change_empresalavanderia',
    #'lavanderia.delete_empresalavanderia',
    #'lavanderia.view_empresalavanderia',
    'lavanderia.add_lavanderia',
    'lavanderia.change_lavanderia',
    'lavanderia.delete_lavanderia',
    'lavanderia.view_lavanderia',
    'vendedora.add_vendedora',
    'vendedora.change_vendedora',
    'vendedora.delete_vendedora',
    'vendedora.view_vendedora',
]

READ_ONLY = [
    'aluguel.view_aluguel',
    #'aluguel.view_aluguelitem',
    #'aluguel.view_aluguelitemlavanderia',
    'anunciante.view_anunciante',
    'cliente.view_cliente',
    #'cliente.view_preferenciacor',
    #'common.view_configuracoes',
    #'common.view_pessoa',
    'item.view_item',
    #'item.view_itembase',
    'lavanderia.view_empresalavanderia',
    'lavanderia.view_lavanderia',
    #'vendedora.view_vendedora',
]

def get_permissions(names):
    res = []
    for p in Permission.objects.all():
        name = f'{p.content_type.app_label}.{p.codename}'
        if name in names:
            res.append(p)
    return res

GROUPS = {
    "Vendedora": VENDEDORA,
    "Leitura": READ_ONLY,
    "Gerente": GERENTE,
    "Admin": ALL,
}

class Command(BaseCommand):
    help = 'Cadastra grupos para as vendedoras'

    def handle(self, *args, **options):
        print('Criando grupos...')
        for k, v in GROUPS.items():
            print(f'Grupo {k}')
            group, _ = Group.objects.get_or_create(name=k)
            group.permissions.set(get_permissions(v))
        for vendedora in Vendedora.objects.all():
            print(f'Vendedora {vendedora.nome}')
            vendedora.get_user()
