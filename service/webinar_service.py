from models.models import *
import stripe
from django.db import transaction
import os
from decimal import Decimal

def create_webinar_stripe(request, name, description, hosted_at, link, image, ticket_expiration, stock, amount, categories):
    stripe_product = None
    stripe_price = None
    stripe.api_key = os.getenv("CLIENT")
    price = float(amount)

    try:

        with transaction.atomic():
            stripe_product = stripe.Product.create(
                name=name,
                description=description
            )

            stripe_price = stripe.Price.create(
                product=stripe_product.id,
                unit_amount=int(Decimal(amount) * 100),
                currency="usd",

            )
        webinar = Webinar.objects.create(
            name=name,
            description=description,
            hosted_at=hosted_at,
            link=link,
            stripe_product_id=stripe_product.id,
            stripe_price_id=stripe_price.id,
            title_image=image,
            ticket_expiration=ticket_expiration,
            price=price,
            stock=stock,
            type='public',
        )
        Webinar_User.objects.create(
            user_id=User.objects.get(id=int(request.user.id)),
            webinar_id=webinar,
            role='HOST',
        )
        category_list = [int(c) for c in categories.split(",") if c.strip()]
        for i in category_list:
            cat = Category.objects.get(id=i)
            webinar.category.add(cat)
        webinar.save()
        return webinar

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


def edit_webinar_stripe(id,name, description, hosted_at, link, image, ticket_expiration, stock, amount, categories):
    stripe_product = None
    stripe_price = None
    stripe.api_key = os.getenv("CLIENT")
    webinar = Webinar.objects.get(id=id)
    price = float(amount)
    new_price = None
    try:

        with transaction.atomic():
            sname = webinar.name
            sdes = webinar.description
            if name and name != webinar.name:
                sname = name
            if description and description != webinar.description:
                sdes = description
            stripe_product = stripe.Product.modify(id=webinar.stripe_product_id, name=sname, description=sdes)
            if amount and amount != webinar.price:
                new_price = stripe.Price.create(
                    product=stripe_product.id,
                    unit_amount=int(Decimal(amount) * 100),
                    currency="usd",
                    metadata={
                        "created_from": "price_update"
                    }
                )
                old_price = stripe.Price.modify(
                    webinar.stripe_price_id,
                    active=False
                )
            if name and name != webinar.name:
                webinar.name = name
            if description and description != webinar.description:
                webinar.description = description
            if image and image != webinar.title_image:
                webinar.title_image = image
            if hosted_at and hosted_at != webinar.hosted_at:
                webinar.hosted_at = hosted_at
            if link and link != webinar.link:
                webinar.link = link
            if new_price:
                webinar.stripe_price_id = new_price.id
            if ticket_expiration and ticket_expiration != webinar.ticket_expiration:
                webinar.ticket_expiration = ticket_expiration
            if price and price != webinar.price:
                webinar.price = price
            if stock and stock != webinar.stock:
                webinar.stock = stock
            if categories and categories != webinar.category:
                webinar.category.clear()
                category_list = [int(c) for c in categories.split(",") if c.strip()]
                for i in category_list:
                    cat = Category.objects.get(id=i)
                    webinar.category.add(cat)
            webinar.save()
            # return render(request, 'host-edit-webinar.html',{'webinar':webinar})
        return webinar

    except Exception as e:
        if stripe_price:
            try:
                stripe.Price.modify(
                    stripe_price.id,
                    active=False
                )
            except:
                pass

        raise e
