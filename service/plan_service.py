from models.models import Plan
import stripe
from django.db import transaction
def create_plan(name,description,amount,api_key,benefit,interval="month",):
    stripe_product = None
    stripe_price = None
    stripe.api_key = api_key
    try:

        with transaction.atomic():
            stripe_product = stripe.Product.create(
                name=name,
                description=description
            )

            stripe_price = stripe.Price.create(
                product=stripe_product.id,
                unit_amount=(amount*100),
                currency="usd",
                recurring={
                    "interval": interval
                }
            )
        print("price_id",stripe_price)
        print("product_id",stripe_product)
        plan = Plan.objects.create(
            name=name,
            description=description,
            stripe_price_id=stripe_price.id,
            stripe_product_id=stripe_product.id,
            benefit=benefit,
            price=amount,
            currency="USD",
            interval=interval,
            is_active=True,
        )

        return plan


    except Exception as e:
        if stripe_price:
            try:
                stripe.Price.modify(
                    stripe_price.id,
                    active=False
                )
            except:
                pass

        if stripe_product:
            try:
                stripe.Product.modify(
                    stripe_product.id,
                    active=False
                )
            except:
                pass

        raise e
def edit_plan(name,description,amount,api_key,benefit,plan_id,interval="month"):
    stripe_product = None
    stripe_price = None
    stripe.api_key = api_key
    plan = Plan.objects.get(id=plan_id)
    price = int(float(amount)*100)
    try:

        with transaction.atomic():
            stripe_product = stripe.Product.modify(id=plan.stripe_product_id,name=name,description=description)
            new_price = stripe.Price.create(
                product=stripe_product.id,
                unit_amount=price,
                currency="usd",
                recurring={
                    "interval": interval
                },
                metadata={
                    "created_from": "price_update"
                }
            )
            old_price = stripe.Price.modify(
                plan.stripe_price_id,
                active=False
            )

            # subscription = stripe.Subscription.retrieve(
            #     "sub_xxxxxxxxx"
            # )
            #
            # subscription_item_id = subscription["items"]["data"][0]["id"]
            #
            # updated_subscription = stripe.Subscription.modify(
            #     "sub_xxxxxxxxx",
            #     items=[
            #         {
            #             "id": subscription_item_id,
            #             "price": "price_premium_xxxxxxxxx",
            #         }
            #     ],
            #     proration_behavior="create_prorations"
            # )


        plan.name = name
        plan.price = float(amount)
        plan.description = description
        plan.benefit = benefit
        plan.interval = interval
        plan.stripe_price_id = new_price.id
        plan.save()
        return plan


    except Exception as e:
        if stripe_price:
            try:
                stripe.Price.modify(
                    stripe_price.id,
                    active=False
                )
            except:
                pass

        if stripe_product:
            try:
                stripe.Product.modify(
                    stripe_product.id,
                    active=False
                )
            except:
                pass

        raise e