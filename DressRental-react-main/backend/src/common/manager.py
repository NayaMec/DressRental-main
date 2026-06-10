from django.db import models


class AutoIdManager(models.Manager):
    def create(self, *args, **kwargs):
        id_max = self.aggregate(models.Max('id'))
        kwargs['id'] = (id_max.get('id__max') or 0) + 1
        return super().create(*args, **kwargs)
