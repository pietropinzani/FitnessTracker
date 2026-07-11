from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_user_specialties_coachrequest'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='profile_picture',
            field=models.ImageField(blank=True, help_text='Optional profile photo. If left empty, a colored initial is shown instead.', null=True, upload_to='profile_pictures/'),
        ),
    ]
