from django.shortcuts import render

# Create your views here.
def CreateSubscription(request):
    return render(request,"subscription.html")