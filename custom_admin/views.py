from functools import wraps
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.shortcuts import render, redirect
from django.urls import reverse
from django.core.paginator import Paginator
from models.models import *
import stripe
from django.utils.crypto import get_random_string

from service.plan_service import *
from check_for_deleted import both
import secrets
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from .send_email import SendMail  # Change this if your email file has a different name
PAGE = 2
import os
def admin_only(func):
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return redirect("webinars")
        return func(request, *args, **kwargs)
    return wrapper

# Create your views here.
@admin_only
@require_POST
def delete_user(request, id):
    both()
    u = User.objects.get(id=id)
    u.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("admin_users")

@admin_only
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
@require_POST
@admin_only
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
    password = request.POST.get('change_password')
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
        print("hi")
        rand_password = get_random_string(12)
        user.set_password(rand_password)
        html_message = render_to_string(
            "password_changed.html",
            {
                "username": user.username,
                "login_url": request.build_absolute_uri(
                    reverse("login")
                ),
                "password": rand_password
            }
        )

        SendMail.send_mail(
            subject="Your Account Password Has Been Updated",
            receiver_email=user.email,
            body=(
                f"Hello {user.username}, your Webinar password has been changed "
                "by an administrator. If you did not expect this, contact support."
            ),
            html_body=html_message
        )
    user.save()
    return redirect("admin_users")
@require_POST
@admin_only
def create_user(request):
    if request.method != "POST":
        return redirect("user")

    username = request.POST.get("username")
    first_name = request.POST.get("first_name")
    last_name = request.POST.get("last_name")
    email = request.POST.get("email")
    gender = request.POST.get("gender")
    birthday = request.POST.get("birthday")

    # Check if the email already exists
    if User.objects.filter(email=email).exists():
        messages.error(request, "The email already exists.")
        print(messages)
        return redirect("admin_users")

        # return redirect("admin_main")

    # Check if the username already exists
    if User.objects.filter(username=username).exists():
        messages.error(request, "The username already exists.")
        print(messages)
        return redirect("admin_users")
        # return redirect("admin_main")

    # Generate a secure temporary password
    temporary_password = secrets.token_urlsafe(32)

    # Create the user
    user = User.objects.create_user(
        username=username,
        password=temporary_password,
        first_name=first_name,
        last_name=last_name,
        email=email,
        birthdate=birthday,
        gender=gender,
        is_staff=request.POST.get("is_staff") == "1"
    )

    # Generate the password setup link
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    setup_url = request.build_absolute_uri(
        reverse("set_user_password", kwargs={
            "uidb64": uid,
            "token": token
        })
    )
    site_url = "http://127.0.0.1:8000/"
    support_url = site_url
    html_message = render_to_string(
        "welcome_email.html",
        {
            "username": user.username,
            "set_password_url": setup_url,
            "support_url": support_url,
            "site_url": site_url,
        }
    )
    # Email the link
    subject = "Set up your account password"

#     body = f"""
# Hello {first_name},
#
# Your account has been created.
#
# Click the link below to choose your password:
#
# {setup_url}
#
# If you did not expect this email, you can ignore it.
# """
    body = html_message
    success, error = SendMail.send_mail(
    subject="Welcome to Webinar!",
    receiver_email=user.email,
    body="Welcome to Webinar! Please set your password.",
    html_body=html_message
)

    if not success:
        user.delete()
        messages.error(request, "Could not send the setup email: " + error)
        return redirect("admin_users")

    messages.success(request, "User created successfully. Password setup email sent.")
    return redirect("admin_users")

def set_user_password(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    # Check that the user and token are valid
    if user is None:
        return HttpResponse("ERROR: User could not be found.")

    if not default_token_generator.check_token(user, token):
        return HttpResponse("ERROR: Password setup token is invalid or expired.")

    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "The passwords do not match.")
            return redirect(request.path)

        try:
            validate_password(password, user)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return redirect(request.path)

        # Save the new password securely
        user.set_password(password)
        user.save()

        messages.success(request, "Your password has been set. You can now log in.")
        return redirect("login")

    return render(request, "set_user_password.html")
@admin_only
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

@admin_only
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
@require_POST
@admin_only
def activate_webinar(request, id):
    both()
    webinar = Webinar.objects.get(id=id)
    webinar.type = "public"
    webinar.save()
    return redirect("admin_webinars")
@require_POST
@admin_only
def deactivate_webinar(request, id):
    both()
    webinar = Webinar.objects.get(id=id)
    webinar.type = "private"
    webinar.save()
    return redirect("admin_webinars")

@admin_only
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
@require_POST
@admin_only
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
@require_POST
@admin_only
def admin_update_plan(request, plan_id):
    both()
    if request.method != "POST":
        return redirect("admin_plans")

    edit_plan(name=request.POST.get("name"),
                description=request.POST.get("description"),
                amount=request.POST.get("price"),
                interval=request.POST.get("interval"),
                api_key=os.getenv("CLIENT"),
                benefit=request.POST.get("benefit"),id=plan_id
)
    return redirect("admin_plans")
@require_POST
@admin_only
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

@require_POST
@admin_only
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

@require_POST
@admin_only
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
@require_POST
@admin_only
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
