from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0002_alter_address_options_alter_cartitem_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='address',
            name='is_pinned',
            field=models.BooleanField(default=False, verbose_name='置顶地址'),
        ),
        migrations.AlterModelOptions(
            name='address',
            options={
                'ordering': ['-is_pinned', '-created_at'],
                'verbose_name': '收货地址',
                'verbose_name_plural': '收货地址',
            },
        ),
    ]
