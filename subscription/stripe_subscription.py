import os
import stripe


def create_checkout_session(lookup_key: str, domain: str, quantity: int = 1) -> str:
    api_key = os.getenv("CLIENT")
    if not api_key:
        raise RuntimeError(
            "Not find your API key in ENV file"
        )

    client = stripe.StripeClient(api_key)

    prices = client.v1.prices.list(params={
        "lookup_keys": [lookup_key],
        "expand": ["data.product"],
    })

    if not prices.data:
        raise ValueError(f"='lookup_key Not find! it is :{lookup_key}' .")

    checkout_session = client.v1.checkout.sessions.create(params={
        "line_items": [
            {
                "price": prices.data[0].id,
                "quantity": quantity,
            },
        ],
        "mode": "subscription",
        "success_url": f"{domain}/success.html?session_id={{CHECKOUT_SESSION_ID}}",
    })

    return checkout_session.url


