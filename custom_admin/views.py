from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.core.paginator import Paginator
from models.models import *
import stripe
from service.plan_service import *
from check_for_deleted import both
PAGE = 2
import os

# Create your views here.
def delete_user(request, id):
    both()
    u = User.objects.get(id=id)
    u.delete()
    return redirect("admin_main")


def user(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")
    if request.GET.get("load_js") == "1":
        qs = User.objects.order_by("id")
        page = request.GET.get("page", 1)
        paginator = Paginator(qs, PAGE)
        current_page = paginator.get_page(page)
        data = [
            {
                "id": u.id,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "username": u.username,
                "email": u.email,
                "is_staff": u.is_staff,
            }
            for u in current_page
        ]
        return JsonResponse({
            "users": data,
            "has_next": current_page.has_next(),
            "has_previous": current_page.has_previous(),
            "current_page": current_page.number,
            "total_pages": paginator.num_pages,
        })
    return render(request, "admin_users.html", {"users": User.objects.all()})


def edit_user(request, id):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")
    user = User.objects.get(id=id)
    username = request.POST.get('username')
    first_name = request.POST.get('first_name')
    last_name = request.POST.get('last_name')
    password = request.POST.get('password')
    email = request.POST.get('email')
    gender = request.POST.get('gender')
    birthday = request.POST.get('birthday')
    if username:
        user.username = username
    if first_name:
        user.first_name = first_name
    if last_name:
        user.last_name = last_name
    if email:
        user.email = email
    if gender:
        user.gender = gender
    if birthday:
        user.birthdate = birthday
    if password:
        pass
    user.save()
    return redirect("admin_main")


def create_user(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")
    username = request.POST.get('username')
    first_name = request.POST.get('first_name')
    last_name = request.POST.get('last_name')
    email = request.POST.get('email')
    gender = request.POST.get('gender')
    birthday = request.POST.get('birthday')
    check = User.objects.filter(email=email).first()
    if check:
        messages.error(request, "The email already exists.")
        return redirect("admin_main")
    check = User.objects.filter(username=username).first()
    if check:
        messages.error(request, "The username already exists.")
        return redirect("admin_main")
    if request.POST.get("is_staff") == "1":
        User.objects.create_user(username=username, password="123", first_name=first_name, last_name=last_name,
                                 email=email, birthdate=birthday, gender=gender, is_staff=True)
    else:
        User.objects.create_user(username=username, password="123", first_name=first_name, last_name=last_name,
                                 email=email, birthdate=birthday, gender=gender)
    return redirect("users")


def main_admin(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")
    return render(request, "admin_home.html", {"users": User.objects.all(), "webinars": Webinar.objects.all(),
                                               "subscriptions": Subscription.objects.all(),
                                               "webinar_users": Webinar_User.objects.all(),
                                               "total_webinars": Webinar.objects.count(),
                                               "total_users": User.objects.count()})


def webinar(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")
    if request.GET.get("load_js") == "1":
        qs = Webinar.objects.order_by("name")
        page = request.GET.get("page", 1)
        paginator = Paginator(qs, PAGE)
        current_page = paginator.get_page(page)
        data = [
            {
                "id": wb.id,
                "title": wb.name,
                "stock": wb.stock or 0,
                "price": float(wb.price),
                "type": wb.type,
            }
            for wb in current_page
        ]
        return JsonResponse({
            "webinars": data,
            "has_next": current_page.has_next(),
            "has_previous": current_page.has_previous(),
            "current_page": current_page.number,
            "total_pages": paginator.num_pages,
        })
    return render(request, "admin_webinars.html", {"webinars": Webinar.objects.all()})


def activate_webinar(request, id):
    both()
    webinar = Webinar.objects.get(id=id)
    webinar.type = "public"
    webinar.save()
    return redirect("admin_webinars")


def deactivate_webinar(request, id):
    both()
    webinar = Webinar.objects.get(id=id)
    webinar.type = "private"
    webinar.save()
    return redirect("admin_webinars")

def admin_plans(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)
        if user.birthdate is None or user.gender is None:
            return redirect("complete")

    load_js = request.GET.get("load_js", 0)
    page = request.GET.get("page", 1)
    stripe.api_key = os.getenv("CLIENT")
    product = stripe.Product.retrieve("prod_UvafSsbqdbP7I7")
    # filters
    search_name = request.GET.get("search_name", "").strip()
    status = request.GET.get("status", "")

    plans = Plan.objects.all().order_by("-created_at")

    if search_name:
        plans = plans.filter(name__icontains=search_name)

    if status:
        # status is passed as "active" / "inactive" from the front end
        plans = plans.filter(is_active=(status == "active"))

    paginator = Paginator(plans, 20)
    current_page = paginator.get_page(page)

    if load_js == "1":
        data = []
        for plan in current_page:
            data.append({
                "id": plan.id,
                "name": plan.name,
                "description": plan.description,
                "benefit": plan.benefit,
                "price": str(plan.price),
                "currency": plan.currency.upper(),
                "interval": plan.interval,
                "interval_display": plan.get_interval_display(),
                "stripe_price_id": plan.stripe_price_id,
                "is_active": plan.is_active,
                "created_at": plan.created_at.strftime("%b %d, %Y"),
            })

        return JsonResponse({
            "plans": data,
            "has_next": current_page.has_next(),
            "has_previous": current_page.has_previous(),
            "current_page": current_page.number,
            "total_pages": paginator.num_pages,
        })

    else:
        return render(request, "admin_plans.html", {
            "plans": current_page,
            "total_plans": Plan.objects.count(),
        })


def admin_create_plan(request):
    both()
    if request.method != "POST":
        return redirect("admin_plans")

    create_plan(name=request.POST.get("name"),
                description=request.POST.get("description"),
                amount=request.POST.get("price"),
                interval=request.POST.get("interval"),
                api_key=os.getenv("CLIENT"),
                benefit=request.POST.get("benefit")
    )
    return redirect("admin_plans")


def admin_update_plan(request, plan_id):
    both()
    if request.method != "POST":
        return redirect("admin_plans")

    edit_plan(name=request.POST.get("name"),
                description=request.POST.get("description"),
                amount=request.POST.get("price"),
                interval=request.POST.get("interval"),
                api_key=os.getenv("CLIENT"),
                benefit=request.POST.get("benefit"),plan_id=plan_id
)
    return redirect("admin_plans")


def admin_activate_plan(request, plan_id):
    both()
    if request.method != "POST":
        return redirect("admin_plans")

    plan = Plan.objects.get(id=plan_id)
    # stripe.Price.delete(plan.stripe_price_id)
    stripe.Product.modify(id=plan.stripe_product_id,active=True)
    plan.is_active = True
    plan.save(update_fields=["is_active", "updated_at"])
    return redirect("admin_plans")


def admin_deactivate_plan(request, plan_id):
    both()
    if request.method != "POST":
        return redirect("admin_plans")
    stripe.api_key = os.getenv("CLIENT")
    plan = Plan.objects.get(id=plan_id)
    # stripe.Price.delete(plan.stripe_price_id)
    stripe.Product.modify(id=plan.stripe_product_id,active=False)

    plan.is_active = False
    plan.save(update_fields=["is_active", "updated_at"])
    return redirect("admin_plans")


def admin_delete_plan(request, plan_id):
    both()
    if request.method != "POST":
        return redirect("admin_plans")

    plan = Plan.objects.get(id=plan_id)

    # guard: don't silently orphan active subscribers on this plan
    if Subscription.objects.filter(plan=plan, status="active").exists():
        # adjust to however you signal errors elsewhere (messages framework, etc.)
        return redirect("admin_plans")

    plan.delete()
    return redirect("admin_plans")

def admin_sub(request):
    both()
    if request.user.is_authenticated:
        user = User.objects.get(id=request.user.id)

        if user.birthdate is None or user.gender is None:
            return redirect("complete")

    load_js = request.GET.get("load_js", 0)
    page = request.GET.get("page", 1)

    # filters
    search_user = request.GET.get("search_user", "").strip()
    search_plan = request.GET.get("search_plan", "").strip()
    status = request.GET.get("status", "")

    subscriptions = Subscription.objects.select_related("user", "plan").order_by("-created_at")

    if search_user:
        subscriptions = subscriptions.filter(user__username__icontains=search_user)

    if search_plan:
        subscriptions = subscriptions.filter(plan__name__icontains=search_plan)

    if status:
        subscriptions = subscriptions.filter(status=status)

    paginator = Paginator(subscriptions, 20)
    current_page = paginator.get_page(page)

    if load_js == "1":
        # print("yes load js for debug reasons bbbbbbbbbbbbbbbbbbbbbbbbbb")

        data = []
        for sub in current_page:
            data.append({
                "id": sub.id,
                "user": str(sub.user),
                "plan": str(sub.plan),
                "status": sub.status,
                "stripe_customer_id": sub.stripe_customer_id or "",
                "stripe_subscription_id": sub.stripe_subscription_id,
                "cancel_at_period_end": sub.cancel_at_period_end,
                "current_period_start": sub.current_period_start.strftime(
                    "%b %d, %Y") if sub.current_period_start else "",
                "current_period_end": sub.current_period_end.strftime(
                    "%b %d, %Y") if sub.current_period_end else "",
                "created_at": sub.created_at.strftime("%b %d, %Y"),
            })

        return JsonResponse({
            "subscriptions": data,
            "has_next": current_page.has_next(),
            "has_previous": current_page.has_previous(),
            "current_page": current_page.number,
            "total_pages": paginator.num_pages,
        })

    else:

        return render(request, "admin_subscriptions.html", {
            "subscriptions": current_page,
            "users": User.objects.all(),
            "plans": Plan.objects.filter(is_active=True),
        })
# if request.GET.get("load_js") == "1":
#     qs = Monthly_Subscription.objects.select_related("user").order_by("id")
#     page = request.GET.get("page", 1)
#     paginator = Paginator(qs, 20)
#     current_page = paginator.get_page(page)
#     data = [
#         {
#             "id": sub.id,
#             "user": str(sub.user),
#             "plan": sub.plan,
#             "started_at": sub.started_at.strftime("%b %d, %Y") if sub.started_at else "",
#             "expires_at": sub.expires_at.strftime("%b %d, %Y") if sub.expires_at else "",
#             "is_active": sub.is_active,
#         }
#         for sub in current_page
#     ]
#     return JsonResponse({
#         "subscriptions": data,
#         "has_next": current_page.has_next(),
#         "has_previous": current_page.has_previous(),
#         "current_page": current_page.number,
#         "total_pages": paginator.num_pages,
#     })
# return render(request, "admin_subscriptions.html", {"subscriptions": Monthly_Subscription.objects.all()})
