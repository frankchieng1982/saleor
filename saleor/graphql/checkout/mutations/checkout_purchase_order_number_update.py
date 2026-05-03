import graphene

from ....checkout.actions import call_checkout_event
from ....webhook.event_types import WebhookEventAsyncType
from ...core import ResolveInfo
from ...core.context import SyncWebhookControlContext
from ...core.descriptions import ADDED_IN_324
from ...core.doc_category import DOC_CATEGORY_CHECKOUT
from ...core.mutations import BaseMutation
from ...core.types import CheckoutError
from ...core.utils import WebhookEventInfo
from ...plugins.dataloaders import get_plugin_manager_promise
from ..types import Checkout


class CheckoutPurchaseOrderNumberUpdate(BaseMutation):
    checkout = graphene.Field(Checkout, description="An updated checkout.")

    class Arguments:
        id = graphene.ID(
            description="The checkout's ID.",
            required=True,
        )
        purchase_order_number = graphene.String(
            description="New purchase order number.",
            required=False,
        )

    class Meta:
        description = (
            "Updates purchase order number in the existing checkout object."
            + ADDED_IN_324
        )
        doc_category = DOC_CATEGORY_CHECKOUT
        error_type_class = CheckoutError
        error_type_field = "checkout_errors"
        webhook_events_info = [
            WebhookEventInfo(
                type=WebhookEventAsyncType.CHECKOUT_UPDATED,
                description="A checkout was updated.",
            )
        ]

    @classmethod
    def perform_mutation(  # type: ignore[override]
        cls,
        _root,
        info: ResolveInfo,
        /,
        *,
        purchase_order_number=None,
        id=None,
    ):
        checkout = cls.get_node_or_error(info, id, only_type=Checkout)
        checkout.purchase_order_number = purchase_order_number
        cls.clean_instance(info, checkout)
        checkout.save(update_fields=["purchase_order_number", "last_change"])
        manager = get_plugin_manager_promise(info.context).get()
        call_checkout_event(
            manager,
            event_name=WebhookEventAsyncType.CHECKOUT_UPDATED,
            checkout=checkout,
        )
        return CheckoutPurchaseOrderNumberUpdate(
            checkout=SyncWebhookControlContext(node=checkout)
        )
