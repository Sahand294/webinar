from functools import wraps

# from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect


from models.models import *
from webinars.forms import WebinarForm
from service.webinar_service import edit_webinar_stripe,create_webinar_stripe
from rest_framework import viewsets
from models.models import Webinar
from .serializers import ProfileSerializer
from check_for_deleted import both
from .stripe_webinar import create_checkout_session_webinar
import stripe
from rest_framework.permissions import IsAuthenticated
import os
class ProfileViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        w_id = Webinar_User.objects.filter(user_id=self.request.user.id,role="HOST").values_list("webinar_id",flat=True)

        queryset = Webinar.objects.filter(id__in=w_id)
        return queryset
    serializer_class = ProfileSerializer

    def perform_create(self, serializer):
        with transaction.atomic():
            webinar = serializer.save()

            Webinar_User.objects.create(
                user=self.request.user,
                webinar=webinar,
                role="HOST"
            )
def completion(func):
    @wraps(func)
    def wrapper(request,*args,**kwargs):
        if request.user.is_authenticated:
            if request.user.gender is None and request.user.birthdate is None:
                request.session['missing info'] = 'both'
                return redirect('complete')
            elif request.user.gender is None:
                request.session['missing info'] = 'gender'
                return redirect('complete')
            elif request.user.birthdate is None:
                request.session['missing info'] = 'birthdate'
                return redirect('complete')
        return func(request,*args,**kwargs)
    return wrapper
def login_required(func):
    @wraps(func)
    def wrapper(request,*args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return func(request, *args, **kwargs)

    return wrapper
def owner_only(func):
    @wraps(func)
    @login_required
    def wrapper(request, *args, **kwargs):
        webinar_id = kwargs.get("id")

        rel_status = Webinar_User.objects.filter(
            webinar_id=webinar_id,
            user_id=request.user.id
        ).first()

        if not rel_status or rel_status.role != "HOST":
            return redirect("home")

        return func(request, *args, **kwargs)

    return wrapper

# Create your views here.
# DECORATOR MODEL DOWN THERE 👇
# from django.http import HttpResponseForbidden
# from functools import wraps
#
# def verified_user_required(view_func):
#     @wraps(view_func)
#     def wrapper(request, *args, **kwargs):
#         if not request.user.is_authenticated:
#             return HttpResponseForbidden("لطفا وارد شوید")
#         if not request.user.profile.is_verified:
#             return HttpResponseForbidden("حساب کاربری شما تایید نشده")
#         return view_func(request, *args, **kwargs)
#     return wrapper
def success_webinar(request):
    w = request.session["webinar id"]
    w = Webinar.objects.get(id=w)
    w.stock -= 1
    w.save()
    Webinar_User.objects.create(
        user_id=User.objects.get(id=int(request.user.id)),
        webinar_id=w,
        role='PARTICIPANT',
    )
    Ticket.objects.create(
        total_price= w.price,
        user_id=request.user,
        webinar_id=w,
        webinar_hosted=False
    )
    return render(request,"subscription_success.html")
@owner_only
def delete_webinar(request,id):
    both()
    stripe.api_key = os.getenv("CLIENT")
    webinar = Webinar.objects.get(id=id)
    stripe.Product.modify(
        webinar.stripe_product_id,
        active=False
    )
    webinar.delete()
    return redirect("webinars")
@login_required
@completion
def webinar_detail(request, id):
    both()

    if request.method == 'POST':
        w = Webinar.objects.get(id=id)

        host = Webinar_User.objects.filter(webinar_id=w.id,role="HOST").first()
        user = User.objects.get(id=host.user_id_id)
        request.session["webinar id"] = w.id
        p = create_checkout_session_webinar(w.stripe_price_id,user.stripe_account_id)
        return redirect(p)
    webinar = Webinar.objects.get(id=id)
    category = []
    for i in webinar.category.values():
        category.append(i["id"])
    host = Webinar_User.objects.filter(webinar_id=webinar.id,role="HOST").first()
    host = User.objects.get(id=host.user_id.id)
    host_name = f"{host.first_name[0].upper()}{host.first_name[1:]} {host.last_name[0].upper()}{host.last_name[1:]}"
    role = Webinar_User.objects.filter(webinar_id=id,user_id=request.user.id).first()

    p = []
    for i in Webinar_User.objects.filter(webinar_id=webinar.id):
        if i.role == "PARTICIPANT":

            u = User.objects.get(id=i.user_id_id)
            p.append(f"{u.first_name[0].upper()}{u.first_name[1:]} {u.last_name[0].upper()}{u.last_name[1:]}")

    if role:
        return render(request, 'webinar.html',
                  {'w': webinar, "user": request.user, "categories":list(Category.objects.all()),
                                                "selected_category":category, "host": host_name,"role":role.role,"participants":p})
    else:
    # if request.method == 'POST':
    #     host_edit_webinar(request, id)
        return render(request, 'webinar.html', {'w': webinar,"user":request.user,"categories":list(Category.objects.all()),
                                                "selected_category":category,"host":host_name})
@owner_only
@login_required
@completion
def edit_webinar(request, id):
    both()

    webinar = Webinar.objects.get(id=id)
    if request.method == 'POST':
        name = request.POST.get('title')
        description = request.POST.get('description')
        if "title_image" in request.FILES:
            image = request.FILES['title_image']
        else:
            image = webinar.title_image
        hosted_at = request.POST.get('hosted_at')
        link = request.POST.get('link')
        ticket_expiration = request.POST.get('ticket_expiration')

        price = request.POST.get('price')
        stock = request.POST.get('stock')
        categories = request.POST.get("category", "")
        w = edit_webinar_stripe(webinar.id,name, description, hosted_at, link, image, ticket_expiration, stock, price, categories)
        return redirect('webinar_detail', w.id)
    else:
        return redirect("webinar_detail",webinar.id)
    # return render(request, 'host-edit-webinar.html',{'webinar':webinar})

@login_required
@completion
def add_webinar(request):
    both()
    if request.method == 'POST':
        form = WebinarForm(request.POST, request.FILES)
        name = request.POST.get('name')
        description = request.POST.get('description')
        image = request.FILES['title_image']
        hosted_at = request.POST.get('hosted_at')
        link = request.POST.get('link')
        ticket_expiration = request.POST.get('ticket_expiration')

        price = request.POST.get('price')
        stock = request.POST.get('stock')
        categories = request.POST.get("category", "")

        w = create_webinar_stripe(request,name,description,hosted_at,link,image,ticket_expiration,stock,price,categories)

        return redirect('webinar_detail', w.id)
    users = User.objects.exclude(id=int(request.user.id))
    return render(request, 'webinar_create.html',{'users':users,"categories":list(Category.objects.all())})