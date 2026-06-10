from django.contrib import admin

from .models import Configuracoes


@admin.register(Configuracoes)
class ConfiguracoesAdmin(admin.ModelAdmin):
    list_display = ('id', 'lavagem_vc', 'lavagem_vl', 'percentual_anunciante',
                    'percentual_vendedora', 'percentual_reserva')
