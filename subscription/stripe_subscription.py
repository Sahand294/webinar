import os
import stripe
from django.urls import reverse

import os
import stripe
from models.models import *
from django.urls import reverse
from django.shortcuts import redirect


stripe.api_key = os.getenv("CLIENT")


def connect_stripe_account(user,plan_id):
    """
    Creates the user's Stripe Connect account and sends them
    to Stripe's onboarding page.
    """
    stripe.api_key = os.getenv("CLIENT")
    ###############################################################
    # CHANGE THIS:
    #
    # Replace this with however you store the Stripe account ID
    # on your User model.
    #
    # Example:
    # user.stripe_account_id
    ###############################################################

    if user.stripe_account_id:
        account_id = user.stripe_account_id

    else:
        account = stripe.Account.create(
            type="express",
            email=user.email,
            capabilities={
                "transfers": {"requested": True},
            }
        )

        account_id = account.id


        user.stripe_account_id = account_id
        user.save()
    account_link = stripe.AccountLink.create(
        account=account_id,

        refresh_url=os.getenv("SITE_URL") + reverse(
            "stripe_connect_refresh"
        ),

        return_url=os.getenv("SITE_URL") + reverse(
            "subscription",
            kwargs={"id": int(plan_id)}
        ),

        type="account_onboarding",
    )

    return account_link.url
def create_checkout_session_subscription(price_id: str) -> str:

    stripe.api_key = os.getenv("CLIENT")
    
    session = stripe.checkout.Session.create(
        mode='subscription',
        line_items=[{
            'price': price_id,  # Your price ID
            'quantity': 1,
        }],
        success_url=os.getenv("SITE_URL") + reverse(
            "payment_subscription_success"
        ) + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=os.getenv("SITE_URL") + reverse(
            "payment_subscription_cancel"
        ) + "?session_id={CHECKOUT_SESSION_ID}",
    )
    # print("this is the variable session used in creating subscription",session)

    return session.url
