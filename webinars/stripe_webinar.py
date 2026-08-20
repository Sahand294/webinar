import os
import stripe
from django.urls import reverse
# def create_checkout_session_webinar(price_id: str) -> str:
#     # Don't put any keys in code. See https://docs.stripe.com/keys-best-practices.
#     # Find your keys at https://dashboard.stripe.com/apikeys.
#     stripe.api_key = os.getenv("CLIENT")
#
#     session = stripe.checkout.Session.create(
#         mode='payment',
#         line_items=[{
#             'price': price_id,  # Your price ID
#             'quantity': 1,
#         }],
#         success_url=os.getenv("SITE_URL") + reverse(
#             "payment_subscription_success"
#         ) + "?session_id={CHECKOUT_SESSION_ID}",
#         cancel_url=os.getenv("SITE_URL") + reverse(
#             "payment_subscription_cancel"
#         ) + "?session_id={CHECKOUT_SESSION_ID}",
#     )
#     print("this is the variable session used in creating subscription", session)
#     # Redirect customer to session.url
#     return session.url
def create_checkout_session_webinar(price_id: str,account_id: str) -> str:
    stripe.api_key = os.getenv("CLIENT")
    price = stripe.Price.retrieve(price_id)
    amount = price.unit_amount
    platform_fee_percent = float(os.getenv("PLATFORM_FEE_PERCENT"))
    application_fee_amount = int(amount * platform_fee_percent / 100)
    print(application_fee_amount)
    session = stripe.checkout.Session.create(
        mode="payment",

        line_items=[{
            "price": price_id,  # Your Stripe Price ID
            "quantity": 1,
        }],

        # This controls what happens to the PaymentIntent
        # created by this Checkout Session.
        payment_intent_data={

            # The amount your platform keeps.
            "application_fee_amount": application_fee_amount,

            # Send the rest of the payment to the host's
            # connected Stripe account.
            "transfer_data": {
                "destination": account_id,
            },
        },

        success_url=os.getenv("SITE_URL") + reverse(
            "payment_webinar_success"
        ) + "?session_id={CHECKOUT_SESSION_ID}",

        cancel_url=os.getenv("SITE_URL") + reverse(
            "payment_subscription_cancel"
        ) + "?session_id={CHECKOUT_SESSION_ID}",
    )



    # Redirect customer to session.url
    return session.url