from django.shortcuts import render
from models.models import Plan
# Create your views here.
def CreateSubscription(request,id):
    sub = Plan.objects.get(id=id)
    # sub = 0
    return render(request,
                  "subscription.html",{"sub":sub})
def CreatePricing(request):
    from models.models import Plan



    print("Plans created:", Plan.objects.count())
    return render(request,"pricing.html",{"plans":Plan.objects.all()})