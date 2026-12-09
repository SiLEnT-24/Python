from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("django1", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="mstuser1",
            old_name="emailid",
            new_name="email",
        ),
        migrations.AlterField(
            model_name="mstuser1",
            name="role",
            field=models.CharField(default="User", max_length=15),
        ),
    ]
