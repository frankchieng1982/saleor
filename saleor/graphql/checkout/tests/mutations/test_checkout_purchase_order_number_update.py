from unittest.mock import ANY, patch

import pytest
from django.test import override_settings

from .....checkout.actions import call_checkout_event
from .....core.models import EventDelivery
from .....product.models import ProductChannelListing, ProductVariantChannelListing
from .....webhook.event_types import WebhookEventAsyncType
from ....core.utils import to_global_id_or_none
from ....tests.utils import get_graphql_content

CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION = """
    mutation checkoutPurchaseOrderNumberUpdate($id: ID!, $purchaseOrderNumber: String) {
        checkoutPurchaseOrderNumberUpdate(id: $id, purchaseOrderNumber: $purchaseOrderNumber) {
            checkout {
                id
                purchaseOrderNumber
            }
            errors {
                field
                message
                code
            }
        }
    }
"""


def test_checkout_purchase_order_number_update(user_api_client, checkout_with_item):
    checkout = checkout_with_item
    checkout.purchase_order_number = None
    checkout.save(update_fields=["purchase_order_number"])
    previous_last_change = checkout.last_change

    purchase_order_number = "PO-2024-001"
    variables = {
        "id": to_global_id_or_none(checkout),
        "purchaseOrderNumber": purchase_order_number,
    }

    response = user_api_client.post_graphql(
        CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION, variables
    )

    content = get_graphql_content(response)
    data = content["data"]["checkoutPurchaseOrderNumberUpdate"]
    assert not data["errors"]
    checkout.refresh_from_db()
    assert checkout.purchase_order_number == purchase_order_number
    assert data["checkout"]["purchaseOrderNumber"] == purchase_order_number
    assert checkout.last_change != previous_last_change


def test_checkout_purchase_order_number_update_with_null_value(
    user_api_client, checkout_with_item
):
    checkout = checkout_with_item
    checkout.purchase_order_number = "PO-2024-001"
    checkout.save(update_fields=["purchase_order_number"])
    previous_last_change = checkout.last_change

    variables = {
        "id": to_global_id_or_none(checkout),
        "purchaseOrderNumber": None,
    }

    response = user_api_client.post_graphql(
        CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION, variables
    )

    content = get_graphql_content(response)
    data = content["data"]["checkoutPurchaseOrderNumberUpdate"]
    assert not data["errors"]
    checkout.refresh_from_db()
    assert checkout.purchase_order_number is None
    assert data["checkout"]["purchaseOrderNumber"] is None
    assert checkout.last_change != previous_last_change


def test_checkout_purchase_order_number_update_with_empty_string(
    user_api_client, checkout_with_item
):
    checkout = checkout_with_item
    checkout.purchase_order_number = "PO-2024-001"
    checkout.save(update_fields=["purchase_order_number"])
    previous_last_change = checkout.last_change

    variables = {
        "id": to_global_id_or_none(checkout),
        "purchaseOrderNumber": "",
    }

    response = user_api_client.post_graphql(
        CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION, variables
    )

    content = get_graphql_content(response)
    data = content["data"]["checkoutPurchaseOrderNumberUpdate"]
    assert not data["errors"]
    checkout.refresh_from_db()
    assert checkout.purchase_order_number == ""
    assert data["checkout"]["purchaseOrderNumber"] == ""
    assert checkout.last_change != previous_last_change


@pytest.mark.parametrize(
    ("channel_listing_model", "listing_filter_field"),
    [
        (ProductVariantChannelListing, "variant_id"),
        (ProductChannelListing, "product__variants__id"),
    ],
)
def test_checkout_purchase_order_number_update_when_line_without_listing(
    channel_listing_model, listing_filter_field, user_api_client, checkout_with_item
):
    checkout = checkout_with_item
    checkout.purchase_order_number = None
    checkout.save(update_fields=["purchase_order_number"])
    previous_last_change = checkout.last_change

    line = checkout.lines.first()

    channel_listing_model.objects.filter(
        channel_id=checkout.channel_id, **{listing_filter_field: line.variant_id}
    ).delete()

    purchase_order_number = "PO-2024-001"
    variables = {
        "id": to_global_id_or_none(checkout),
        "purchaseOrderNumber": purchase_order_number,
    }

    response = user_api_client.post_graphql(
        CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION, variables
    )

    content = get_graphql_content(response)
    data = content["data"]["checkoutPurchaseOrderNumberUpdate"]
    assert not data["errors"]
    checkout.refresh_from_db()
    assert checkout.purchase_order_number == purchase_order_number
    assert data["checkout"]["purchaseOrderNumber"] == purchase_order_number
    assert checkout.last_change != previous_last_change


@patch(
    "saleor.graphql.checkout.mutations.checkout_purchase_order_number_update.call_checkout_event",
    wraps=call_checkout_event,
)
@patch("saleor.webhook.transport.synchronous.transport.send_webhook_request_sync")
@patch(
    "saleor.webhook.transport.asynchronous.transport.send_webhook_request_async.apply_async"
)
@patch(
    "saleor.webhook.transport.asynchronous.transport.generate_deferred_payloads.apply_async"
)
@override_settings(PLUGINS=["saleor.plugins.webhook.plugin.WebhookPlugin"])
@override_settings(WEBHOOK_DEFERRED_PAYLOAD_QUEUE_NAME="deferred_queue")
def test_checkout_purchase_order_number_update_triggers_webhooks(
    mocked_generate_deferred_payloads,
    mocked_send_webhook_request_async,
    mocked_send_webhook_request_sync,
    wrapped_call_checkout_event,
    setup_checkout_webhooks,
    settings,
    user_api_client,
    checkout_with_item,
    address,
):
    mocked_send_webhook_request_sync.return_value = []
    (
        webhook,
        webhook_any_type,
    ) = setup_checkout_webhooks

    checkout = checkout_with_item
    checkout.shipping_address = address
    checkout.billing_address = address
    checkout.save()

    purchase_order_number = "PO-2024-001"
    variables = {
        "id": to_global_id_or_none(checkout),
        "purchaseOrderNumber": purchase_order_number,
    }

    response = user_api_client.post_graphql(
        CHECKOUT_PURCHASE_ORDER_NUMBER_UPDATE_MUTATION, variables
    )

    content = get_graphql_content(response)
    assert not content["data"]["checkoutPurchaseOrderNumberUpdate"]["errors"]

    assert EventDelivery.objects.filter(webhook=webhook).count() == 1
    assert EventDelivery.objects.filter(webhook=webhook_any_type).count() == 1
    assert wrapped_call_checkout_event.called
    call_args = wrapped_call_checkout_event.call_args

    assert call_args[0][0] == WebhookEventAsyncType.CHECKOUT_UPDATED
    assert call_args[0][1].pk == checkout.pk
    assert call_args[1]["webhooks"] == ANY
