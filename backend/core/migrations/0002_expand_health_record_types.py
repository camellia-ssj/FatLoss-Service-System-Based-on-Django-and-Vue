from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='healthrecord',
            name='record_type',
            field=models.CharField(
                max_length=20,
                choices=[
                    ('height', '身高'),
                    ('weight', '体重'),
                    ('bust', '胸围'),
                    ('waist', '腰围'),
                    ('hip', '臀围'),
                    ('bodyfat', '体脂率'),
                    ('calories', '卡路里'),
                    ('water', '饮水量'),
                ],
                verbose_name='记录类型'
            ),
        ),
    ]
