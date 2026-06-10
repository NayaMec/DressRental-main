from django.core.files.storage import FileSystemStorage
from django.conf import settings


class FixPathFileSystemStorage(FileSystemStorage):
    def path(self, name):
        name = name.replace('/upload/', '').replace('upload/', '')
        return super().path(name)

    def get_available_name(self, name, max_length=None):
        if self.exists(name):
            self.delete(name)
        return name
