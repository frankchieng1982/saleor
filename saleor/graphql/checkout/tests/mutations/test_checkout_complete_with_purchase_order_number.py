from unittest.mock import patch

import graphene
import pytest

from .....checkout import calculations
from .....checkout.fetch import fetch_checkout_info, fetch_checkout_lines
from .....checkout.models import Checkout
from .....order.models import Order
from .....plugins.manager import get_plugins_manager
from ....tests.utils import get_graphql_content

MUTATION_ORDER_CREATE_FROM_CHECKOUT = """
    mutation orderCreateFromCheckout($id: ID!) {
        orderCreateFromCheckout(id: $id) {
            errors {
                field
                message
                code
            }
            order {
                id
                token
                purchaseOrderNumber
            }
        }
    }
"""


@patch("saleor.order.actions.order_created")
@patch("saleor.plugins.manager.PluginsManager.calculate_checkout_total")
def test_order_from_checkout_with_purchase_order_number(
    mocked_calculate_checkout_total,
    order_created_mock,
    app_api_client,
    permission_handle_checkouts,
    site_settings,
    checkout_with_gift_card,
    gift_card,
    address,
    address_usa,
    checkout_delivery,
    customer_user,
):
    checkout = checkout_with_gift_card
    checkout.shipping_address = address
    checkout.assigned_delivery = checkout_delivery(checkout)
    checkout.billing_address = address_usa
    checkout.user = customer_user
    purchase_order_number = "PO-2024-001"
    checkout.purchase_order_number = purchase_order_number
    checkout.save()

    manager = get_plugins_manager(allow_replica=False)
    lines, _ = fetch_checkout_lines(checkout)
    checkout_info = fetch_checkout_info(checkout, lines, manager)
    total = calculations.calculate_checkout_total_with_gift_cards(
        manager, checkout_info, lines
    )
    mocked_calculate_checkout_total.return_value = total

    channel = checkout.channel
    channel.automatically_confirm_all_new_orders = True
    channel.save()

    orders_count = Order.objects.count()
    variables = {"id": graphene.Node.to_global_id("Checkout", checkout.pk)}
    response = app_api_client.post_graphql(
        MUTATION_ORDER_CREATE_FROM_CHECKOUT,
        variables,
        permissions=[permission_handle_checkouts],
    )

    content = get_graphql_content(response)
    data = content["data"]["orderCreateFromCheckout"]
    assert not data["errors"]

    assert Order.objects.count() == orders_count + 1
    order = Order.objects.first()
    assert order is not None
    assert order.purchase_order_number == purchase_order_number
    assert data["order"]["purchaseOrderNumber"] == purchase_order_number


@patch("saleor.order.actions.order_created")
@patch("saleor.plugins.manager.PluginsManager.calculate_checkout_total")
def test_order_from_checkout_with_purchase_order_number_null(
    mocked_calculate_checkout_total,
    order_created_mock,
    app_api_client,
    permission_handle_checkouts,
    site_settings,
    checkout_with_gift_card,
    gift_card,
    address,
    address_usa,
    checkout_delivery,
    customer_user,
):
    checkout = checkout_with_gift_card
    checkout.shipping_address = address
    checkout.assigned_delivery = checkout_delivery(checkout)
    checkout.billing_address = address_usa
    checkout.user = customer_user
    checkout.purchase_order_number = None
    checkout.save()

    manager = get_plugins_manager(allow_replica=False)
    lines, _ = fetch_checkout_lines(checkout)
    checkout_info = fetch_checkout_info(checkout, lines, manager)
    total = calculations.calculate_checkout_total_with_gift_cards(
        manager, checkout_info, lines
    )
    mocked_calculate_checkout_total.return_value = total

    channel = checkout.channel
    channel.automatically_confirm_all_new_orders = True
    channel.save()

    orders_count = Order.objects.count()
    variables = {"id": graphene.Node.to_global_id("Checkout", checkout.pk)}
    response = app_api_client.post_graphql(
        MUTATION_ORDER_CREATE_FROM_CHECKOUT,
        variables,
        permissions=[permission_handle_checkouts],
    )

    content = get_graphql_content(response)
    data = content["data"]["orderCreateFromCheckout"]
    assert not data["errors"]

    assert Order.objects.count() == orders_count + 1
    order = Order.objects.first()
    assert order is not None
    assert order.purchase_order_number is None
    assert data["order"]["purchaseOrderNumber"] is None


@patch("saleor.order.actions.order_created")
@patch("saleor.plugins.manager.PluginsManager.calculate_checkout_total")
def test_order_from_checkout_with_purchase_order_number_empty_string(
    mocked_calculate_checkout_total,
    order_created_mock,
    app_api_client,
    permission_handle_checkouts,
    site_settings,
    checkout_with_gift_card,
    gift_card,
    address,
    address_usa,
    checkout_delivery,
    customer_user,
):
    checkout = checkout_with_gift_card
    checkout.shipping_address = address
    checkout.assigned_delivery = checkout_delivery(checkout)
    checkout.billing_address = address_usa
    checkout.user = customer_user
    checkout.purchase_order_number = ""
    checkout.save()

    manager = get_plugins_manager(allow_replica=False)
    lines, _ = fetch_checkout_lines(checkout)
    checkout_info = fetch_checkout_info(checkout, lines, manager)
    total = calculations.calculate_checkout_total_with_gift_cards(
        manager, checkout_info, lines
    )
    mocked_calculate_checkout_total.return_value = total

    channel = checkout.channel
    channel.automatically_confirm_all_new_orders = True
    channel.save()

    orders_count = Order.objects.count()
    variables = {"id": graphene.Node.to_global_id("Checkout", checkout.pk)}
    response = app_api_client.post_graphql(
        MUTATION_ORDER_CREATE_FROM_CHECKOUT,
        variables,
        permissions=[permission_handle_checkouts],
    )

    content = get_graphql_content(response)
    data = content["data"]["orderCreateFromCheckout"]
    assert not data["errors"]

    assert Order.objects.count() == orders_count + 1
    order = Order.objects.first()
    assert order is not None
    assert order.purchase_order_number == ""
    assert data["order"]["purchaseOrderNumber"] == ""
