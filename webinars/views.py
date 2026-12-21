from rest_framework.exceptions import ValidationError
from functools import wraps

from django.contrib import messages
# from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect
from django.utils import timezone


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
from rest_framework.exceptions import APIException
from django.views.decorators.http import require_POST
class ProfileViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        w_id = Webinar_User.objects.filter(user_id=self.request.user.id,role="HOST").values_list("webinar_id",flat=True)

        queryset = Webinar.objects.filter(id__in=w_id)
        return queryset
    serializer_class = ProfileSerializer
    def perform_destroy(self,instance):
        w = instance
        stripe.api_key = os.getenv("CLIENT")
        if Ticket.objects.filter(webinar_id=instance).exists() and instance.hosted_at > timezone.now():
            raise ValidationError("Cannot delete a webinar with tickets before it is hosted.")
        try:
            stripe.Product.modify(
                w.stripe_product_id,
                active=False
            )
        except stripe.StripeError:
            raise APIException("could not delete webinar please try again")
        w.delete()
    def perform_update(self, serializer):
        with transaction.atomic():
            data = serializer.validated_data
            categories = ",".join(
                str(category.pk) for category in data.get("category", serializer.instance.category.all()
            ))
            try:
                webinar = edit_webinar_stripe(serializer.instance.id,data.get("name", serializer.instance.name),data.get("description", serializer.instance.description),
                                              data.get("hosted_at", serializer.instance.hosted_at),data.get("link", serializer.instance.link),
                data.get("title_image", serializer.instance.title_image),data.get("ticket_expiration", serializer.instance.ticket_expiration),data.get("stock", serializer.instance.stock),data.get("price", serializer.instance.price),categories)
            except stripe.StripeError:
                raise APIException("Your webinar couldn't be updated please try again")

            serializer.instance = webinar
    def perform_create(self, serializer):
        with transaction.atomic():
            data = serializer.validated_data
            categories = ",".join(
                str(category.pk) for category in data["category"]
            )
            try:
                webinar = create_webinar_stripe(self.request,data["name"],data["description"],data["hosted_at"],data["link"],
                data["title_image"],data["ticket_expiration"],data["stock"],data["price"],categories)
            except stripe.StripeError:
                raise APIException("Your webinar couldn't be created please try again")

            serializer.instance = webinar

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
@require_POST
def delete_webinar(request,id):
    both()
    stripe.api_key = os.getenv("CLIENT")
    webinar = Webinar.objects.get(id=id)
    if Ticket.objects.filter(webinar_id=webinar).exists() and webinar.hosted_at > timezone.now():
        messages.error(request, "Cannot delete a webinar with tickets before it is hosted.")
        return redirect("webinar_detail", id)
    try:
        stripe.Product.modify(
            webinar.stripe_product_id,
            active=False
        )
    except stripe.StripeError:
        messages.error(request,"we ran into an error while trying to delete your webinar please try again")
        return redirect("webinar_detail",id)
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
        if form.is_valid():
            name = form.cleaned_data['name']
            description = form.cleaned_data['description']
            image = form.cleaned_data['title_image']
            hosted_at = form.cleaned_data['hosted_at']
            link = form.cleaned_data['link']
            ticket_expiration = form.cleaned_data['ticket_expiration']

            price = form.cleaned_data['price']
            stock = form.cleaned_data['stock']
            categories = form.cleaned_data['category']

            w = create_webinar_stripe(request,name,description,hosted_at,link,image,ticket_expiration,stock,price,categories)

            return redirect('webinar_detail', w.id)
    users = User.objects.exclude(id=int(request.user.id))
    return render(request, 'webinar_create.html',{'users':users,"categories":list(Category.objects.all())})