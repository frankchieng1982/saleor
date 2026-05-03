from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("checkout", "0093_propagate_checkout_delivery"),
    ]

    operations = [
        migrations.AddField(
            model_name="checkout",
            name="purchase_order_number",
            field=models.CharField(
                blank=True, db_index=True, max_length=255, null=True
            ),
        ),
    ]
