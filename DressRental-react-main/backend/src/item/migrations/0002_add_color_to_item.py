from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('item', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='itembase',
            name='cor',
            field=models.CharField(
                db_column='COR',
                max_length=255,
                blank=True,
                null=True
            ),
        ),
    ]