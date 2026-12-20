import os
import stripe
from webinars.views import login_required,completion

from django.contrib.auth import authenticate
from django.shortcuts import render, redirect
from models.models import *
from check_for_deleted import both
from custom_admin.send_email import SendMail
# Create your views here.
@completion
def home(request):
    both()

    webinars = Webinar.objects.all()
    print("")
    special_webinars = []
    # for i in webinars:
    #     i.delete()

    return render(request, 'index.html',
                  {'webinars': webinars, 'special_webinars': special_webinars, "user": request.user})


@completion
def contact(request):
    both()

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("topic")
        message = request.POST.get("message")

        # Compose the email
        email_subject = f"Contact Form Submission: {subject}"
        email_body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"

        # Send the email
        success, response_message = SendMail.send_mail(
            subject=email_subject,
            receiver_email=os.getenv("SUPPORT_EMAIL"),
            body=email_body,
            reply_to=email
        )

        if success:
            return render(request, 'contact.html', {'success_message': 'Your message has been sent successfully!'})
        else:
            return render(request, 'contact.html', {'error_message': f'Failed to send message: {response_message}'})
    return render(request, 'contact.html',{"support_email": os.getenv("SUPPORT_EMAIL")})




from django.core.paginator import Paginator
from django.http import JsonResponse

# views.py


@completion
def get_webinar_by_js(request):
    both()

    load_js = request.GET.get("load_js", 0)

    #
    page = request.GET.get("page", 1)
    name_get_webinar = request.GET.get("name_webinar", "").strip()
    cats = request.GET.getlist("cats")
    price = request.GET.get("price", "any")

    webinars = Webinar.objects.prefetch_related("category").order_by("name")
    webinars = webinars.filter(type="public")
    # for i in webinars:
    #     i.delete()
    if name_get_webinar:
        webinars = webinars.filter(name__icontains=name_get_webinar)

    if cats and "All" not in cats:
        for i in cats:
            webinars = webinars.filter(category__name__iexact=i)
    if price == "free":
        webinars = webinars.filter(price=0)
    elif price == "under20":
        webinars = webinars.filter(price__lt=20)
    elif price == "under50":
        webinars = webinars.filter(price__lt=50)

    paginator = Paginator(webinars, 2)
    current_page = paginator.get_page(page)

    if load_js == "1":
        # print("yes load js for debugg reasons bbbbbbbbbbbbbbbbbbbbbbbbbb")


        data = []
        for webinar in current_page:
            data.append({
                "title": webinar.name,
                "blurb": webinar.description,
                "price": float(webinar.price),
                "id": webinar.id,
                "when": webinar.hosted_at.strftime("%b %d, %Y · %I:%M %p"),
                "seatsLeft": webinar.stock or 0,
                "link": webinar.link,
                "image": webinar.title_image.url if webinar.title_image else "",
                "categories": list(webinar.category.values_list("name", flat=True))
            })

        return JsonResponse({
            "webinars": data,
            "has_next": current_page.has_next(),
            "has_previous": current_page.has_previous(),
            "current_page": current_page.number,
            "total_pages": paginator.num_pages
        })
    else:


        paginator = Paginator(webinars, 2)
        current_page = paginator.get_page(page)


        return render(request, "webinars.html", {
            "webinars": current_page
        })