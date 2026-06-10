from django import template
from django.utils import formats
from num2words import num2words

register = template.Library()

MESES = {
    1: 'janeiro',
    2: 'fevereiro',
    3: 'março',
    4: 'abril',
    5: 'maio',
    6: 'junho',
    7: 'julho',
    8: 'agosto',
    9: 'setembro',
    10: 'outubro',
    11: 'novembro',
    12: 'dezembro'
}

@register.filter
def percentage_words(value):
    if value:
        value_pct = value * 100
        value_normalized = value_pct.normalize()
        value_desc = num2words(value_normalized, lang='pt-BR')
        return "{0}% ({1} porcento)".format(
            formats.localize(value_normalized, use_l10n=True),
            value_desc)

@register.filter
def data_extenso(value):
    if value:
        day_desc = num2words(value.day, lang='pt_BR')
        month_desc = MESES[value.month]
        year_desc = num2words(value.year, lang='pt_BR')
        return f"{day_desc} de {month_desc} de {year_desc}"

@register.filter
def dia_extenso(value):
    if value:
        return num2words(value.day, lang='pt_BR')

@register.filter
def mes_extenso(value):
    if value:
        return MESES[value.month]

@register.filter
def ano_extenso(value):
    if value:
        return num2words(value.year, lang='pt_BR')

@register.filter
def moeda_extenso(value):
    if value:
        return num2words(value, lang='pt_BR', to='currency')
