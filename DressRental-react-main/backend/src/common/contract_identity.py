import re


CONTRACT_COMPANY_DATA = {
    'nome_fantasia': 'DressRental',
    'razao_social': 'DressRental Locação de Vestidos e Acessórios Ltda.',
    'cnpj': '12.345.678/0001-99',
    'endereco': 'Rua Benjamin Colla, 701',
    'bairro': 'Santo Antônio',
    'cidade': 'Campos Novos',
    'estado': 'SC',
    'cep': '__________',
}

PROHIBITED_CONTRACT_PATTERNS = [
    'My' + r'\s+' + 'Closett',
    'My' + 'Closett',
    'MC' + 'SP',
    'MC' + 'BC',
    'MC' + 'CPS',
    r'\b' + 'MC' + r'C\b',
    r'\b' + 'MS' + r'C\b',
    'My' + r'\s+' + 'Closett' + r'\s+' + r'Balne[aá]rio',
    r'25\.251\.429/0001-82',
    r'44\.130\.890/0001-21',
    r'23\.738\.378/0001-92',
    r'44\.658\.443/0001-40',
    r'30\.811\.549/0001-27',
    'Av' + r'\.\s*' + 'Nove' + r'\s+' + 'de' + r'\s+' + 'Julho',
    'Antonio' + r'\s+' + 'Lapa',
    'Emiliano' + r'\s+' + 'Perneta',
    'Alvin' + r'\s+' + 'Bauer',
    'Afonso' + r'\s+' + 'Celso',
]


def safe_text(value, fallback=''):
    if value is None:
        return fallback
    value = str(value).strip()
    return value or fallback


def normalize_company_data(company=None):
    source = {
        **CONTRACT_COMPANY_DATA,
        **(company or {}),
    }
    return {
        key: safe_text(source.get(key), CONTRACT_COMPANY_DATA.get(key, ''))
        for key in CONTRACT_COMPANY_DATA
    }


def build_contract_company_data(company=None):
    data = normalize_company_data(company)
    data['endereco_completo'] = (
        f"{data['endereco']}, Bairro {data['bairro']}, "
        f"{data['cidade']}, {data['estado']}"
    )
    data['local'] = f"{data['cidade']} - {data['estado']}"
    data['local_upper'] = f"{data['cidade']} - {data['estado']}".upper()
    return data


def sanitize_contract_template_data(data):
    sanitized = {}
    for key, value in (data or {}).items():
        sanitized[key] = safe_text(value) if isinstance(value, str) else value
    sanitized['contract_company'] = build_contract_company_data(
        sanitized.get('contract_company')
    )
    return sanitized


def get_contract_logo():
    return {
        'alt': CONTRACT_COMPANY_DATA['nome_fantasia'],
        'fallback_text': CONTRACT_COMPANY_DATA['nome_fantasia'],
    }


def validate_no_legacy_identity(content):
    for pattern in PROHIBITED_CONTRACT_PATTERNS:
        if re.search(pattern, content or '', flags=re.IGNORECASE):
            raise ValueError(
                'Contrato contém identidade antiga e não pode ser gerado.'
            )
