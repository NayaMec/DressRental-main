# pylint: disable=arguments-differ, unused-argument
from rest_framework import serializers

from drf_extra_fields.fields import HybridImageField
from drf_extra_fields.compat import string_types

from common.views import get_path_hash
from common.enums import TIPO_ITEM
from .models import Item
from django.core.files.images import get_image_dimensions
from django.core.cache import cache
from django.conf import settings


class KeepHybridImageField(HybridImageField):
    def to_internal_value(self, data):
        if isinstance(data, string_types): # pragma: no branch
            base_url = '/'
            view = self.context.get('view')
            if hasattr(view, 'get_object') and 'pk' in view.kwargs.keys():
                media_url = base_url + 'media'
                instance = view.get_object()
                if media_url in data:
                    return instance.url
            static_url = base_url + 'static'
            if static_url in data:
                return None
        return super().to_internal_value(data)

    def to_representation(self, value):
        if value == '/img/item/default.png':
            return '/static/img/item/default.png'
        if isinstance(value, string_types): # pragma: no branch
            path = value # pragma: no cover
        else:
            path = super().to_representation(value) or ''
        path = path.replace('/upload', '').replace('upload', '')
        if path: # pragma: no branch
            return '/media/' + get_path_hash(path) + path
        else:
            return None # pragma: no cover


class ItemSerializer(serializers.ModelSerializer):
    url = KeepHybridImageField(required=False, use_url=False, allow_null=True)
    tipo_item = serializers.ChoiceField(choices=TIPO_ITEM)
    url_thumbnail = serializers.SerializerMethodField()
    anunciante_nome = serializers.CharField(
        source='anunciante.nome', read_only=True)
    valor_lavanderia = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True)
    data_entrada = serializers.DateTimeField(
        format="%Y-%m-%d", input_formats=["%Y-%m-%d"], required=False, allow_null=True)
    valor_aluguel = serializers.DecimalField(
        max_digits=19, decimal_places=2)
    valor_caucao = serializers.DecimalField(
        max_digits=19, decimal_places=2)
    
    size = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = (
            'id',
            'referencia',
            'valor_aluguel',
            'valor_caucao',
            'descricao',
            'data_entrada',
            'anunciante',
            'anunciante_nome',
            'tamanho',
            'marca',
            'cor',
            'tipo_item',
            'ativo',
            'descricao',
            'url',
            'url_thumbnail',
            'is_alugado',
            'is_lavanderia',
            'valor_lavanderia',
            'size',
        )
        read_only_fields = ('id', 'ativo', 'url_thumbnail', 'anunciante_nome', 'is_alugado', 'size')
    

    # FIXME se está alugado, se está na lavanderia

    def validate(self, value):
        tipo_item = value.pop('tipo_item')
        if tipo_item == 'ACESSORIO':
            value['tipo'] = 'A'
        else:
            value['tipo'] = 'V'
            if tipo_item == 'VESTIDO_LONGO':
                value['longo'] = 1
            else:
                value['longo'] = 0
        return value

    def get_url_thumbnail(self, value):
        url = value.url_thumbnail
        if url == "/img/item/default.png":
            url = '/static/img/item/default.png'
        if url and 'upload' in url:
            url = url.replace('/upload', '').replace('upload', '')
            url = '/media/' + get_path_hash(url) + url
        return url
    
    
    # TODO dimensoes das imagens, com cache
    def get_size(self, value):
        url = str(value.url)
        width, height = 600, 421
        if url and 'upload' in url:
            cache_base = url.replace('/upload', '').replace('upload', '')
            cache_key = f'img:{cache_base}'
            data = cache.get(cache_key)
            if data:
                width, height = data
            else:
                file_path = url.replace('/upload', settings.MEDIA_ROOT).replace('upload', settings.MEDIA_ROOT)
                width, height = get_image_dimensions(file_path)
                cache.set(cache_key, (width, height), None)
        return {
            'width': width,
            'height': height
        }
