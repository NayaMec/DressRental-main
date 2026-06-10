from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.contrib.auth.models import Permission, Group

from aluguel.models import Aluguel, AluguelItem, AluguelItemLavanderia
from anunciante.models import Anunciante
from cliente.models import Cliente, PreferenciaCor
from common.models import Pessoa
from item.models import Item, ItemBase
from lavanderia.models import Lavanderia, EmpresaLavanderia
from mensagem.models import MailMessage, MailEvent
from pagamento.models import PagamentoAnunciante, PagamentoCliente
from vendedora.models import Vendedora


from item.factories import ItemFactory, VestidoLongoFactory, VestidoCurtoFactory, AcessorioFactory

from cliente.factories import ClienteFactory

from vendedora.management.commands.vendegroups import GROUPS, get_permissions

TAMANHOS = (
    ('34', 'Tamanho 34'),
    ('36', 'Tamanho 36'),
    ('38', 'Tamanho 38'),
    ('40', 'Tamanho 40'),
    ('42', 'Tamanho 42'),
    ('44', 'Tamanho 44'),
    ('46', 'Tamanho 46'),
    ('48', 'Tamanho 48'),
    ('50', 'Tamanho 50'),
    ('xx', 'Tamanho xx'),
)

VALORES = (
    (100, 'R$ 100,00'),
    (250, 'R$ 250,00'),
    (500, 'R$ 500,00'),
    (750, 'R$ 750,00'),
    (1000, 'R$ 1000,00'),
    (1250, 'R$ 1250,00'),
    (1500, 'R$ 1500,00'),
    (2000, 'R$ 2000,00'),
    (2500, 'R$ 2500,00'),
    (3000, 'R$ 3000,00'),
    (3500, 'R$ 3500,00'),
    (4000, 'R$ 4000,00'),
    (5000, 'R$ 5000,00'),
    (6000, 'R$ 6000,00'),
)

class Command(BaseCommand):
    help = 'Gera a base de dados local para testes iniciais.'

    def delete_all(self):
        print(f'Apagando dados teste...')
        PagamentoAnunciante.objects.all().delete()
        PagamentoCliente.objects.all().delete()

        AluguelItemLavanderia.objects.all().delete()
        Lavanderia.objects.all().delete()
        EmpresaLavanderia.objects.all().delete()

        AluguelItem.objects.all().delete()
        Aluguel.objects.all().delete()

        Item.objects.all().delete()
        ItemBase.objects.all().delete()

        MailMessage.objects.all().delete()
        MailEvent.objects.all().delete()

        PreferenciaCor.objects.all().delete()
        for o in Cliente.objects.all():
            o.delete(keep_parents=True)
        for o in Anunciante.objects.all():
            o.delete(keep_parents=True)
        for o in Vendedora.objects.all():
            o.delete(keep_parents=True)

        Pessoa.objects.all().delete()

        User.objects.all().delete()
    
    def groups(self):
        for k, v in GROUPS.items():
            print(f'Criando grupo {k}')
            group, _ = Group.objects.get_or_create(name=k)
            group.permissions.set(get_permissions(v))

    def create(self):
        empresa = EmpresaLavanderia.objects.create(nome="DressRental")
        admin = User.objects.create_user('admin', 'admin@admin.com', 'admin', is_superuser=True)
        admin.groups.add(Group.objects.get(name='Admin'))
        gerente = User.objects.create_user('gerente', 'gerente@admin.com', 'gerente')
        gerente.groups.add(Group.objects.get(name='Gerente'))
        anunciante = Anunciante.objects.create(nome='DressRental', numero="1")
        anunciante2 = Anunciante.objects.create(nome='Anunciante', numero="2")
        Anunciante.objects.create(nome='Inativa', numero="3", ativo=False)
        vendedora = Vendedora.objects.create(nome='DressRental', pessoa=anunciante.pessoa, user=gerente)
        vendedora2 = Vendedora.objects.create(nome='Vendedora')

        print("criando items")
        for x in range(1, 20):
            Item.objects.create(
                referencia=f'Item_{x}',
                tipo='V',
                longo=1,
                anunciante=anunciante2,
                valor_aluguel=9000.0,
                ativo=x!=1)
            VestidoLongoFactory.create(
                anunciante=anunciante,
                tamanho=TAMANHOS[x%len(TAMANHOS)][0],
                valor_aluguel=VALORES[x%len(VALORES)][0],
            )
            VestidoCurtoFactory.create(
                anunciante=anunciante,
                tamanho=TAMANHOS[x%len(TAMANHOS)][0],
                valor_aluguel=VALORES[x%len(VALORES)][0],
            )
            AcessorioFactory.create(
                anunciante=anunciante,
                valor_aluguel=VALORES[x%len(VALORES)][0],
            )
        #for x in range(1, 200):
        print("criando clientes")
        ClienteFactory.create_batch(200)

        





    def handle(self, *args, **options):
        self.delete_all()
        self.groups()
        self.create()
