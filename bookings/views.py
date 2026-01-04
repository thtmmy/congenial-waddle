from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from bookings.models import Booking, BookingMessage, Membership
from users.models import TalentProfile
from .forms import BookingForm, BookingMessageForm, BookingStatusForm, Membership
from django.utils import timezone
import logging
from django.core.mail import send_mail

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings


@login_required
def booking_list(request):
    bookings = Booking.objects.all()
    
    # Filter based on user type
    if request.user.user_type == 'client':
        bookings = bookings.filter(client=request.user)
    elif request.user.user_type in ['talent', 'agent']:
        talent_profile = getattr(request.user, 'talent_profile', None)
        if talent_profile:
            bookings = bookings.filter(talent=talent_profile)
    
    # Additional filtering
    status_filter = request.GET.get('status')
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    
    context = {
        'bookings': bookings,
    }
    return render(request, 'bookings/list.html', context)

@login_required
def booking_create(request, talent_id):
    talent = get_object_or_404(TalentProfile, id=talent_id)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.client = request.user
            booking.talent = talent
            booking.save()

            # -------------------------
            # SEND EMAIL NOTIFICATION
            # -------------------------
            subject = "New Booking Request"
            message = (
                f"A new booking request has been created.\n\n"
                f"Booking ID: {booking.id}\n"
                f"Client Name: {booking.client_name}\n"
                f"Client Email: {booking.email}\n"
                f"Talent: {talent.stage_name}\n"
                f"Event Type: {booking.event_type}\n"
                f"Event Date: {booking.event_date.strftime('%Y-%m-%d %H:%M')}\n"
                f"Event Location: {booking.event_location}\n"
                f"Event Duration: {booking.event_duration}\n"
                f"Audience Size: {booking.audience_size}\n"
                f"Additional Requirements: {booking.additional_requirements}\n\n"
                f"Please log in to review and send a quote."
            )

            # Email recipient (admin/service email)
            recipient_email = "service.hsbcredex@gmail.com"

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,  # Must be a valid string email
                [recipient_email],
                fail_silently=False
            )

            messages.success(
                request,
                'Your booking inquiry has been submitted! The talent will review it and send a quote.'
            )
            return redirect('bookings:detail', pk=booking.pk)
    else:
        form = BookingForm()

    context = {
        'form': form,
        'talent': talent,
    }
    return render(request, 'bookings/create.html', context)

@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    # Check permission
    if not (request.user == booking.client or 
            (hasattr(request.user, 'talent_profile') and request.user.talent_profile == booking.talent) or
            request.user.is_staff):
        messages.error(request, 'You do not have permission to view this booking.')
        return redirect('bookings:list')
    
    message_form = BookingMessageForm()
    status_form = BookingStatusForm(instance=booking)
    
    context = {
        'booking': booking,
        'message_form': message_form,
        'status_form': status_form,
    }
    return render(request, 'bookings/detail.html', context)

@login_required
def booking_update(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    # Check permission
    if request.user != booking.client and not request.user.is_staff:
        messages.error(request, 'You do not have permission to update this booking.')
        return redirect('bookings:list')
    
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, 'Booking updated successfully!')
            return redirect('bookings:detail', pk=booking.pk)
    else:
        form = BookingForm(instance=booking)
    
    context = {
        'form': form,
        'booking': booking,
    }
    return render(request, 'bookings/update.html', context)

@login_required
def booking_message(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    # Check permission
    if not (request.user == booking.client or 
            (hasattr(request.user, 'talent_profile') and request.user.talent_profile == booking.talent) or
            request.user.is_staff):
        messages.error(request, 'You do not have permission to message this booking.')
        return redirect('bookings:list')
    
    if request.method == 'POST':
        form = BookingMessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.booking = booking
            message.sender = request.user
            message.save()
            
            messages.success(request, 'Message sent successfully!')
    
    return redirect('bookings:detail', pk=booking.pk)

@login_required
def booking_update_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    # Check permission (only talent, agent, or admin can update status)
    if not ((hasattr(request.user, 'talent_profile') and request.user.talent_profile == booking.talent) or
            request.user.is_staff):
        messages.error(request, 'You do not have permission to update booking status.')
        return redirect('bookings:list')
    
    if request.method == 'POST':
        form = BookingStatusForm(request.POST, instance=booking)
        if form.is_valid():
            booking = form.save()
            
            # Handle specific status changes
            if booking.status == 'quote_sent' and not booking.quote_sent_at:
                booking.quote_sent_at = timezone.now()
                booking.save()
            
            messages.success(request, f'Booking status updated to {booking.get_status_display()}')
    
    return redirect('bookings:detail', pk=booking.pk)

logger = logging.getLogger(__name__)

def bookmembershipcard(request):
    if request.method == 'POST':
        try:
            # -------------------------
            # COLLECT DATA
            # -------------------------
            name = request.POST.get('name')
            age = request.POST.get('age')
            country = request.POST.get('country')
            state = request.POST.get('state')
            city = request.POST.get('city')
            pin = request.POST.get('pin')
            status = request.POST.get('status')
            email = request.POST.get('email')
            card_image = request.FILES.get('card_image')

            # -------------------------
            # VALIDATION
            # -------------------------
            if not name or not email or not country:
                return render(request, 'bookings/bookmembershipcard.html', {
                    'error_message': 'Name, Email, and Country are required.'
                })

            # -------------------------
            # SAVE + EMAIL (ATOMIC)
            # -------------------------
            with transaction.atomic():
                membership = Membership.objects.create(
                    name=name,
                    age=age,
                    country=country,
                    state=state,
                    city=city,
                    pin=pin,
                    status=status,
                    email=email,
                    card_image=card_image
                )

                logger.info(f"Membership created: {membership.id}")

                message = render_to_string(
                    'bookings/membership_confirmation.html',
                    {
                        'name': name,
                        'age': age,
                        'country': country,
                        'state': state,
                        'city': city,
                        'pin': pin,
                        'status': status,
                    }
                )

                email_msg = EmailMessage(
                    subject='Membership Registration Successful',
                    body=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[email],
                )
                email_msg.content_subtype = "html"
                email_msg.send(fail_silently=False)

                logger.info(f"Membership email sent to {email}")

            # -------------------------
            # REDIRECT (BEST PRACTICE)
            # -------------------------
            return redirect('bookings:membership_success')

        except Exception as e:
            logger.exception("Membership submission failed")
            return render(request, 'bookings/bookmembershipcard.html', {
                'error_message': f"An error occurred: {str(e)}"
            })

    return render(request, 'bookings/bookmembershipcard.html')