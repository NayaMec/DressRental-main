from datetime import datetime

import os

from django.db import models
from django.db.models.fields.files import ImageFieldFile
from imagekit.utils import suggest_extension, generate

from .specs import Original, Thumbnail


class ProcessedImageFieldFile(ImageFieldFile):
    def save(self, name, content, save=True):

        _, ext = os.path.splitext(name)

        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')

        original_spec = Original(source=content)
        thumbnail_spec = Thumbnail(source=content)

        ext = suggest_extension(name, original_spec.format)
        original_name = '%s%s' % (date_str, ext)
        thumbnail_name = '%ssmall%s' % (date_str, ext)
        original_content = generate(original_spec)
        thumbnail_content = generate(thumbnail_spec)

        name = self.field.generate_filename(self.instance, thumbnail_name)

        self.instance.url_thumbnail = name

        super().save(original_name, original_content, save)
        self.storage.save(name, thumbnail_content,
                          max_length=self.field.max_length)


class ProcessedImageField(models.ImageField):
    attr_class = ProcessedImageFieldFile
