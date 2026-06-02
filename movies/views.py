# movies/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.contrib import messages

from .models import Screening
from .forms import StudentSignUpForm
import razorpay
from django.conf import settings
from .models import Ticket
import random
THRESHOLD = 2


def index(request):
    """Landing page with Student Login / Admin Login buttons."""
    return render(request, 'index.html')


def signup(request):
    """Student signup (college email validation is in the form)."""
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            full_name = form.cleaned_data.get('full_name')
            email = form.cleaned_data.get('email')
            if full_name:
                user.first_name = full_name
            user.email = email
            user.save()
            login(request, user)
            return redirect('screenings_list')
    else:
        form = StudentSignUpForm()
    return render(request, 'signup.html', {'form': form})



@login_required
def screenings_list(request):
    screenings = Screening.objects.order_by('screening_datetime')

    

    return render(request, 'screenings_list.html', {
        'screenings': screenings,
        'now': timezone.now()
    })


@login_required
def toggle_interest(request, pk):
    print("TOGGLE INTEREST HIT FOR:",pk)
    if request.method != 'POST':
        return JsonResponse({'success': False})

    scr = get_object_or_404(Screening, pk=pk)

    if scr.is_deadline_passed():
        return JsonResponse({'success': False, 'message': 'Deadline passed'})

    # Toggle interest ONLY for logged-in user
    if request.user in scr.interested_students.all():
        scr.interested_students.remove(request.user)
        interested = False
    else:
        scr.interested_students.add(request.user)
        interested = True

    return JsonResponse({
        'success': True,
        'interested': interested,
        'count': scr.interested_students.count()
    })





@login_required
def purchase_ticket(request, pk):
    scr = get_object_or_404(Screening, pk=pk)

    if not scr.confirmed:
        messages.error(request, "Movie not confirmed yet.")
        return redirect('screenings_list')

    if request.user not in scr.interested_students.all():
        messages.error(request, "Only interested students can purchase.")
        return redirect('screenings_list')

    # Prevent double booking
    if Ticket.objects.filter(user=request.user, screening=scr).exists():
        messages.warning(request, "You already booked a ticket.")
        return redirect('screenings_list')

    if request.method == 'POST':
        seat_no = f"A{Ticket.objects.filter(screening=scr).count() + 1}"

        Ticket.objects.create(
            user=request.user,
            screening=scr,
            seat_number=seat_no,
            payment_id="DEMO_PAYMENT_ID"
        )

        messages.success(request, "🎟 Ticket booked successfully!")
        return redirect('screenings_list')

    return render(request, 'purchase.html', {'screening': scr})








def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user and user.is_staff:
            login(request, user)
            return redirect('/admin/')  # 🔥 MAIN CHANGE
        else:
            messages.error(request, "Invalid admin credentials.")

    return render(request, 'admin_login.html')


def logout_view(request):
    """Simple logout and redirect to student login page."""
    logout(request)
    return redirect('login')

@login_required
def payment_success(request, pk):
    scr = get_object_or_404(Screening, pk=pk)
    payment_id = request.POST.get('razorpay_payment_id')

    seat_no = f"A{scr.ticket_holders.count() + 1}"

    Ticket.objects.create(
        user=request.user,
        screening=scr,
        seat_number=seat_no,
        payment_id=payment_id
    )

    scr.ticket_holders.add(request.user)

    messages.success(request, "🎟️ Ticket booked successfully!")
    return render(request, 'ticket.html', {
        'screening': scr,
        'seat': seat_no
    })
