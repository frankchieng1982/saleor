from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("order", "0221_remove_digital_orderevents"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="purchase_order_number",
            field=models.CharField(
                blank=True, db_index=True, max_length=255, null=True
            ),
        ),
    ]
