from django.conf import settings

UFS = [
    ('AC', 'AC'),
    ('AL', 'AL'),
    ('AP', 'AP'),
    ('AM', 'AM'),
    ('BA', 'BA'),
    ('CE', 'CE'),
    ('DF', 'DF'),
    ('ES', 'ES'),
    ('GO', 'GO'),
    ('MA', 'MA'),
    ('MT', 'MT'),
    ('MS', 'MS'),
    ('MG', 'MG'),
    ('PA', 'PA'),
    ('PB', 'PB'),
    ('PR', 'PR'),
    ('PE', 'PE'),
    ('PI', 'PI'),
    ('RJ', 'RJ'),
    ('RN', 'RN'),
    ('RS', 'RS'),
    ('RO', 'RO'),
    ('RR', 'RR'),
    ('SC', 'SC'),
    ('SP', 'SP'),
    ('SE', 'SE'),
    ('TO', 'TO'),
]

UFS = [(settings.DEFAULT_UF, settings.DEFAULT_UF)] + \
    [(k, v) for (k, v) in UFS if k != settings.DEFAULT_UF]


STATUS_ALUGUEL = (
    ('RESERVA', 'Reserva'),
    ('ANDAMENTO', 'Andamento'),
    ('FINALIZADO', 'Finalizado'),
    ('CANCELADO', 'Cancelado'),
)

TIPO_EVENTO = (
    ('CASAMENTO', 'Casamento'),
    ('FORMATURA', 'Formatura'),
    ('ANIVERSARIO', 'Aniversário'),
    ('OUTROS', 'Outros'),
)

PEPEL_EVENTO = (
    ('CONVIDADA', 'Convidada'),
    ('MADRINHA', 'Madrinha'),
    ('MAE_NOIVA', 'Mãe de noiva'),
    ('MAE_NOIVO', 'Mãe de noivo'),
    ('NOIVA', 'Noiva'),
    ('FORMANDA', 'Formanda'),
    ('MAE_FORMANDA', 'Mãe de Formanda'),
    ('MAE_FORMANDO', 'Mãe de Formando'),
    ('ANIVERSARIANTE', 'Aniversariante'),
    ('ANIVERSARIANTE_15ANOS', 'Aniversariante 15 anos'),
)

ESTADO_CIVIL = (
    ('solteira', 'Solteira'),
    ('casada', 'Casada'),
    ('divorciada', 'Divorciada'),
    ('viuva', 'Viúva'),
)

TIPO_ITEM = (
    ('VESTIDO_LONGO', 'Vestido Longo'),
    ('VESTIDO_CURTO', 'Vestido Curto'),
    ('ACESSORIO', 'Acessório'),
)

STATUS_LAVANDERIA = (
    ('ANDAMENTO', 'Andamento'),
    ('AGENDADO', 'Agendado'),
    ('FINALIZADO', 'Finalizado'),
)

STATUS_EMAIL = (
    ('DELIVERED', 'Entregue'),
    ('FAILED', 'Erro'),
)

TIPO_PAGAMENTO_ANUNCIANTE = (
    ('DINHEIRO', 'Dinheiro'),
    ('DEPOSITO', 'Depósito'),
    ('CHEQUE', 'Cheque'),
    ('CARTAO', 'Cartão'),
    ('VALE', 'Vale'),
    ('OUTRO', 'Outro'),
)

TIPO_PAGAMENTO_CLIENTE = (
    ('DINHEIRO', 'Dinheiro'),
    ('DEPOSITO', 'Depósito'),
    ('CHEQUE', 'Cheque'),
    ('CARTAO', 'Cartão'),
    ('CARTAO_DEBITO', 'Cartão de Débito'),
    ('CARTAO_CREDITO_1X', 'Cartão de Crédito 1x'),
    ('CARTAO_CREDITO_2X', 'Cartão de Crédito 2x'),
    ('CARTAO_CREDITO_3X', 'Cartão de Crédito 3x'),
    ('VALE', 'Vale'),
    ('OUTRO', 'Outro'),
)
