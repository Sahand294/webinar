from http.client import HTTPResponse
from django.http import HttpResponse
from django.shortcuts import redirect
from django.shortcuts import render
import stripe
import os
from check_for_deleted import both
from models.models import *
from datetime import datetime,timedelta
from .stripe_subscription import create_checkout_session_subscription,connect_stripe_account
# Create your views here.
def become_host(request):
    both()
    stripe_url = connect_stripe_account(request.user,int(request.session["plan_id"]))

    return redirect(stripe_url)
def CreateSubscription(request,id):
    both()
    stripe.api_key = os.getenv("CLIENT")
    account = stripe.Account.retrieve(
        request.user.stripe_account_id
    )

    if not account.details_submitted:
        request.session["plan_id"] = id
        return redirect("stripe_connect_refresh")
    sub = Plan.objects.get(id=id)
    request.session["plan_id"] = int(id)
    c = create_checkout_session_subscription(price_id=sub.stripe_price_id)
    return redirect(c)
def cancel_subscription(request):
    both()
    return render(request,"subscription_cancel.html")
def StopSubscription(request,id):
    print(id)
    both()
    sub = Subscription.objects.get(id=id)
    plan = Plan.objects.get(id=sub.plan_id)
    sub.cancel_at_period_end = True
    sub.save()
    stripe.api_key = os.getenv("CLIENT")
    subscription = stripe.Subscription.modify(
        sub.stripe_subscription_id,
        cancel_at_period_end=True,
    )
    return redirect("account")
def success_subscription(request):
    both()
    plan = Plan.objects.get(id=int(request.session["plan_id"]))
    del request.session["plan_id"]

    user = User.objects.get(id=request.user.id)
    now = datetime.now()
    if plan.interval == "month":
        future = now + timedelta(days=30)
    elif plan.interval == "3 months":
        future = now + timedelta(days=90)
    elif plan.interval == "6 months":
        future = now + timedelta(days=180)
    elif plan.interval == "year":
        future = now + timedelta(days=365)
    stripe.api_key = os.getenv("CLIENT")
    session_id = request.GET.get("session_id")
    session = stripe.checkout.Session.retrieve(session_id)

    Subscription.objects.create(
        stripe_customer_id=session["customer"],
        stripe_subscription_id=session["subscription"],
        status="working",
        current_period_start=now,
        current_period_end=future,
        cancel_at_period_end=False,
        plan_id=plan.id,
        user_id=user.id
    )
    return render(request,"subscription_success.html")
def CreatePricing(request):
    both()




    return render(request,"pricing.html",{"plans":Plan.objects.all()})