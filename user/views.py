from django.contrib.auth import authenticate, login,logout
from django.contrib.sessions.models import Session
from django.shortcuts import render, redirect
from check_for_deleted import both
from models.models import *
from webinars.views import login_required,completion
from django.db.models import Sum

# Create your views here.

def signup(request):
    both()

    if request.method == 'POST':

        first_name = request.POST.get('firstname')
        last_name = request.POST.get('lastname')
        username = request.POST.get('username')
        gender = request.POST.get('gender')
        birthday = request.POST.get('birthday')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if  User.objects.filter(email=email).first():
            return render(request, 'signup.html',{"error":"Email already taken"})
        if  User.objects.filter(username=username).first():
            return render(request, 'signup.html',{"error":"Username already taken"})
        user = User.objects.create_user(username=username, password=password, first_name=first_name, last_name=last_name, email=email,birthdate=birthday,gender=gender)
        user.save()
        return redirect('login')
    return render(request, 'signup.html')
def complete(request):
    both()
    if request.method == 'POST':
        gender = request.POST.get('gender')
        birthday = request.POST.get('birthday')

        user = User.objects.get(id=request.user.id)
        if birthday:
            user.birthdate = birthday
        if gender:
            user.gender = gender
        user.save()
        return redirect('home')
    info = request.session['missing info']
    del request.session
    return render(request, 'complete_profile.html',{'info':info})
def Login(request):
    both()
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request,user)
            # Session.objects.create(logged=user)
            return redirect('home')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')
def Logout(request):
    both()
    logout(request)
    return redirect('home')
@login_required
@completion
def Account(request):
    both()
    user = User.objects.get(id=request.user.id)

    if request.method == 'POST':
        # template field names: firstname, lastname, new_password (not "password")
        if request.POST.get('username'):
            user.username = request.POST['username']
        if request.POST.get('firstname'):
            user.first_name = request.POST['firstname']
        if request.POST.get('lastname'):
            user.last_name = request.POST['lastname']
        if request.POST.get('email'):
            user.email = request.POST['email']
        if request.POST.get('gender'):
            user.gender = request.POST['gender']
        if request.POST.get('birthday'):
            user.birthdate = request.POST['birthday']
        if request.POST.get('new_password'):
            user.set_password(request.POST['new_password'])
        user.save()
        return redirect('account')
    your_webinars, others_webinars = [], []
    memberships = Webinar_User.objects.filter(user_id=user.id).select_related('webinar_id')
    for m in memberships:
        w = m.webinar_id
        if m.role == Role_webinar.HOST.value:
            your_webinars.append(w)
        else:
            others_webinars.append(w)

    # ---- ticket history ----
    tickets = (Ticket.objects.filter(user_id=user)
               .select_related('webinar_id')
               .order_by('-created_at'))

    payment_history = [{
        'type': 'ticket',
        'description': t.webinar_id.name,
        'date': t.created_at,
        'amount': t.total_price,
        'webinar_id': t.webinar_id_id,  # raw id for {% url %}
        'hosted': bool(t.webinar_hosted),  # None/False -> not hosted yet
    } for t in tickets]

    total_ticket_spend = tickets.aggregate(s=Sum('total_price'))['s'] or 0
    total_subscription_spend = 0  # fill in from your Subscription/payment model

    context = {
        'user': user,
        'hosted': your_webinars,
        'joined': others_webinars,
        'payment_history': payment_history,
        'total_ticket_spend': total_ticket_spend,
        'total_subscription_spend': total_subscription_spend,
        'total_spend': total_ticket_spend + total_subscription_spend,
        'has_active_subscription': False,
    }

    sub = Subscription.objects.filter(user_id=request.user.id, status="working").first()
    if sub:
        if sub.cancel_at_period_end:
            renew = False
            renew_message = f"Subscription wil fully end at {sub.current_period_end.strftime("%B %d, %Y, %I:%M %p")}"
        else:
            renew = True
            renew_message = f"Renewing at {sub.current_period_end.strftime("%B %d, %Y, %I:%M %p")}"
        context.update({
            'renew':renew,
            'renew_message':renew_message,
            'has_active_subscription': True,
            'active_subscription': Plan.objects.get(id=sub.plan_id),
            'subscription': sub,
            'webinars_left': 10,
            'webinars_remaining': 10,  # template's pluralize uses this name
        })

    return render(request, 'account.html', context)
def delete_account(request):
    both()
    user = User.objects.get(id=request.user.id)
    logout(request)
    user.delete()
    return redirect("home")