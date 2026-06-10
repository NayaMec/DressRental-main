# pylint: disable=import-outside-toplevel
from datetime import datetime
from django.db import models
from django.dispatch import receiver
from anymail.signals import post_send, tracking


class MailMessage(models.Model):
    # Field name made lowercase.
    id = models.CharField(db_column='ID', primary_key=True, max_length=255)

    class Meta:
        #managed = False
        db_table = 'MAIL_MESSAGE'


class MailEvent(MailMessage):
    message = models.OneToOneField(
        'MailMessage', models.DO_NOTHING, db_column='ID_MAIL_MESSAGE', primary_key=True,
        max_length=255, parent_link=True, related_name='event')  # Field name made lowercase.
    # Field name made lowercase.
    status = models.CharField(db_column='STATUS', max_length=255)
    # Field name made lowercase.
    timestamp = models.CharField(db_column='TIMESTAMP', max_length=255)

    class Meta:
        #managed = False
        db_table = 'MAIL_EVENT'


def handle_message(event, original_status):
    if original_status == 'delivered':
        status = 'DELIVERED'
    elif original_status in ('failed', 'rejected', 'invalid', 'bounced'):
        status = 'FAILED'
    else:
        status = None
    if event.message_id is not None:
        message_id = str(event.message_id).replace('<', '').replace('>', '')
        mail_message, _ = MailMessage.objects.get_or_create(
            id=message_id)
        if status:
            MailEvent.objects.update_or_create(
                message=mail_message,
                defaults={
                    'id': message_id,
                    'timestamp': int(datetime.timestamp(event.timestamp)),
                    'status': status
                }
            )
        return mail_message


@receiver(post_send)
def handle_sent_message(sender, message, status, esp_name, **kwargs):  # pylint: disable=W0613
    from aluguel.models import AluguelItem
    for _, recipient_status in status.recipients.items():
        mail_message = handle_message(recipient_status, recipient_status.status)
        aluguel_item = AluguelItem.objects.get(id=message.metadata.get('aluguel_item'))
        aluguel_item.email = mail_message
        aluguel_item.save()


@receiver(tracking)
def handle_track(sender, event, esp_name, **kwargs):  # pylint: disable=W0613
    handle_message(event, event.event_type)
