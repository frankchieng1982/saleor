import graphene
import pytest

from .....order import OrderStatus
from .....order.models import Order
from ....tests.utils import get_graphql_content

DRAFT_ORDER_CREATE_WITH_PO_NUMBER_MUTATION = """
    mutation draftCreate(
            $input: DraftOrderCreateInput!
        ) {
            draftOrderCreate(
                input: $input
            ) {
                errors {
                    field
                    code
                    message
                }
                order {
                    id
                    status
                    purchaseOrderNumber
                }
            }
        }
"""


DRAFT_ORDER_UPDATE_WITH_PO_NUMBER_MUTATION = """
    mutation draftUpdate(
        $id: ID!,
        $input: DraftOrderInput!,
    ) {
        draftOrderUpdate(
            id: $id,
            input: $input
        ) {
            errors {
                field
                code
                message
            }
            order {
                id
                purchaseOrderNumber
                searchVector
            }
        }
    }
"""


def test_draft_order_create_with_purchase_order_number(
    staff_api_client,
    permission_group_manage_orders,
    staff_user,
    customer_user,
    variant,
    channel_USD,
):
    permission_group_manage_orders.user_set.add(staff_api_client.user)
    variant_id = graphene.Node.to_global_id("ProductVariant", variant.id)
    user_id = graphene.Node.to_global_id("User", customer_user.id)
    channel_id = graphene.Node.to_global_id("Channel", channel_USD.id)
    purchase_order_number = "PO-2024-001"

    variables = {
        "input": {
            "user": user_id,
            "lines": [{"variantId": variant_id, "quantity": 1}],
            "channelId": channel_id,
            "purchaseOrderNumber": purchase_order_number,
        }
    }

    response = staff_api_client.post_graphql(
        DRAFT_ORDER_CREATE_WITH_PO_NUMBER_MUTATION, variables
    )
    content = get_graphql_content(response)

    assert not content["data"]["draftOrderCreate"]["errors"]
    data = content["data"]["draftOrderCreate"]["order"]
    assert data["status"] == OrderStatus.DRAFT.upper()
    assert data["purchaseOrderNumber"] == purchase_order_number

    order = Order.objects.first()
    assert order is not None
    assert order.purchase_order_number == purchase_order_number


def test_draft_order_create_with_purchase_order_number_null(
    staff_api_client,
    permission_group_manage_orders,
    staff_user,
    customer_user,
    variant,
    channel_USD,
):
    permission_group_manage_orders.user_set.add(staff_api_client.user)
    variant_id = graphene.Node.to_global_id("ProductVariant", variant.id)
    user_id = graphene.Node.to_global_id("User", customer_user.id)
    channel_id = graphene.Node.to_global_id("Channel", channel_USD.id)

    variables = {
        "input": {
            "user": user_id,
            "lines": [{"variantId": variant_id, "quantity": 1}],
            "channelId": channel_id,
            "purchaseOrderNumber": None,
        }
    }

    response = staff_api_client.post_graphql(
        DRAFT_ORDER_CREATE_WITH_PO_NUMBER_MUTATION, variables
    )
    content = get_graphql_content(response)

    assert not content["data"]["draftOrderCreate"]["errors"]
    data = content["data"]["draftOrderCreate"]["order"]
    assert data["purchaseOrderNumber"] is None

    order = Order.objects.first()
    assert order is not None
    assert order.purchase_order_number is None


def test_draft_order_update_with_purchase_order_number(
    staff_api_client,
    permission_group_manage_orders,
    draft_order,
):
    permission_group_manage_orders.user_set.add(staff_api_client.user)
    order = draft_order
    assert order.purchase_order_number is None

    order_id = graphene.Node.to_global_id("Order", order.id)
    purchase_order_number = "PO-2024-002"

    variables = {
        "id": order_id,
        "input": {
            "purchaseOrderNumber": purchase_order_number,
        },
    }

    response = staff_api_client.post_graphql(
        DRAFT_ORDER_UPDATE_WITH_PO_NUMBER_MUTATION, variables
    )
    content = get_graphql_content(response)

    assert not content["data"]["draftOrderUpdate"]["errors"]
    data = content["data"]["draftOrderUpdate"]["order"]
    assert data["purchaseOrderNumber"] == purchase_order_number
    assert data["searchVector"] is not None

    order.refresh_from_db()
    assert order.purchase_order_number == purchase_order_number
    assert order.search_vector is not None


def test_draft_order_update_with_purchase_order_number_null(
    staff_api_client,
    permission_group_manage_orders,
    draft_order,
):
    permission_group_manage_orders.user_set.add(staff_api_client.user)
    order = draft_order
    order.purchase_order_number = "PO-2024-001"
    order.save(update_fields=["purchase_order_number"])

    order_id = graphene.Node.to_global_id("Order", order.id)

    variables = {
        "id": order_id,
        "input": {
            "purchaseOrderNumber": None,
        },
    }

    response = staff_api_client.post_graphql(
        DRAFT_ORDER_UPDATE_WITH_PO_NUMBER_MUTATION, variables
    )
    content = get_graphql_content(response)

    assert not content["data"]["draftOrderUpdate"]["errors"]
    data = content["data"]["draftOrderUpdate"]["order"]
    assert data["purchaseOrderNumber"] is None

    order.refresh_from_db()
    assert order.purchase_order_number is None


def test_draft_order_update_with_purchase_order_number_empty_string(
    staff_api_client,
    permission_group_manage_orders,
    draft_order,
):
    permission_group_manage_orders.user_set.add(staff_api_client.user)
    order = draft_order
    order.purchase_order_number = "PO-2024-001"
    order.save(update_fields=["purchase_order_number"])

    order_id = graphene.Node.to_global_id("Order", order.id)

    variables = {
        "id": order_id,
        "input": {
            "purchaseOrderNumber": "",
        },
    }

    response = staff_api_client.post_graphql(
        DRAFT_ORDER_UPDATE_WITH_PO_NUMBER_MUTATION, variables
    )
    content = get_graphql_content(response)

    assert not content["data"]["draftOrderUpdate"]["errors"]
    data = content["data"]["draftOrderUpdate"]["order"]
    assert data["purchaseOrderNumber"] == ""

    order.refresh_from_db()
    assert order.purchase_order_number == ""
