from imagekit import ImageSpec
from imagekit.processors import ResizeToFit


class Original(ImageSpec):
    processors = [ResizeToFit(1024, 1024)]
    format = 'JPEG'
    options = {'quality': 90}


class Thumbnail(ImageSpec):
    processors = [ResizeToFit(260, 260)]
    format = 'JPEG'
    options = {'quality': 70}
