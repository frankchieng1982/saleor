import graphene
import pytest

from .....checkout.models import Checkout
from ....tests.utils import get_graphql_content

MUTATION_CHECKOUT_CREATE_WITH_PO_NUMBER = """
    mutation createCheckout($checkoutInput: CheckoutCreateInput!) {
      checkoutCreate(input: $checkoutInput) {
        checkout {
          id
          token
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


def test_checkout_create_with_purchase_order_number(
    api_client, stock, graphql_address_data, channel_USD
):
    variant = stock.product_variant
    variant_id = graphene.Node.to_global_id("ProductVariant", variant.id)
    test_email = "test@example.com"
    purchase_order_number = "PO-2024-001"

    variables = {
        "checkoutInput": {
            "channel": channel_USD.slug,
            "lines": [{"quantity": 1, "variantId": variant_id}],
            "email": test_email,
            "purchaseOrderNumber": purchase_order_number,
        }
    }
    assert not Checkout.objects.exists()
    response = api_client.post_graphql(
        MUTATION_CHECKOUT_CREATE_WITH_PO_NUMBER, variables
    )
    content = get_graphql_content(response)["data"]["checkoutCreate"]

    assert not content["errors"]
    new_checkout = Checkout.objects.first()
    assert new_checkout is not None
    assert new_checkout.purchase_order_number == purchase_order_number
    assert content["checkout"]["purchaseOrderNumber"] == purchase_order_number


def test_checkout_create_with_purchase_order_number_null(
    api_client, stock, graphql_address_data, channel_USD
):
    variant = stock.product_variant
    variant_id = graphene.Node.to_global_id("ProductVariant", variant.id)
    test_email = "test@example.com"

    variables = {
        "checkoutInput": {
            "channel": channel_USD.slug,
            "lines": [{"quantity": 1, "variantId": variant_id}],
            "email": test_email,
            "purchaseOrderNumber": None,
        }
    }
    assert not Checkout.objects.exists()
    response = api_client.post_graphql(
        MUTATION_CHECKOUT_CREATE_WITH_PO_NUMBER, variables
    )
    content = get_graphql_content(response)["data"]["checkoutCreate"]

    assert not content["errors"]
    new_checkout = Checkout.objects.first()
    assert new_checkout is not None
    assert new_checkout.purchase_order_number is None
    assert content["checkout"]["purchaseOrderNumber"] is None


def test_checkout_create_with_purchase_order_number_empty_string(
    api_client, stock, graphql_address_data, channel_USD
):
    variant = stock.product_variant
    variant_id = graphene.Node.to_global_id("ProductVariant", variant.id)
    test_email = "test@example.com"

    variables = {
        "checkoutInput": {
            "channel": channel_USD.slug,
            "lines": [{"quantity": 1, "variantId": variant_id}],
            "email": test_email,
            "purchaseOrderNumber": "",
        }
    }
    assert not Checkout.objects.exists()
    response = api_client.post_graphql(
        MUTATION_CHECKOUT_CREATE_WITH_PO_NUMBER, variables
    )
    content = get_graphql_content(response)["data"]["checkoutCreate"]

    assert not content["errors"]
    new_checkout = Checkout.objects.first()
    assert new_checkout is not None
    assert new_checkout.purchase_order_number == ""
    assert content["checkout"]["purchaseOrderNumber"] == ""
