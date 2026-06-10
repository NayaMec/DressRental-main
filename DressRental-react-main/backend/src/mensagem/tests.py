from datetime import datetime
from django.test import TestCase
from anymail.signals import tracking, AnymailTrackingEvent
from .models import MailMessage


class TrackTestCase(TestCase):
    def send_signal(self, event_type):
        event = AnymailTrackingEvent(
            event_type=event_type,
            message_id='key',
            timestamp=datetime.now()
        )
        tracking.send(sender=self.__class__, event=event, esp_name='test')

    def test_delivered(self):
        self.send_signal('delivered')
        instance = MailMessage.objects.get(id='key')
        self.assertEqual(instance.event.status, 'DELIVERED')

    def test_fauiled(self):
        self.send_signal('bounced')
        instance = MailMessage.objects.get(id='key')
        self.assertEqual(instance.event.status, 'FAILED')

    def test_other(self):
        self.send_signal('other')
        instance = MailMessage.objects.get(id='key')
        self.assertFalse(hasattr(instance, 'event'))
    
    def test_invalid(self):
        event = AnymailTrackingEvent(
            event_type='delivered',
            message_id=None,
            timestamp=datetime.now()
        )
        tracking.send(sender=self.__class__, event=event, esp_name='test')
        total = MailMessage.objects.exclude(id='key').count()
        self.assertEquals(total, 0)
