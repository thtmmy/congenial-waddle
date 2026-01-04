from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Payment, PaymentMethod
from bookings.models import Booking
from .forms import PaymentForm, PaymentVerificationForm

@login_required
def payment_methods_list(request):
    methods = PaymentMethod.objects.filter(is_active=True)
    context = {
        'methods': methods,
    }
    return render(request, 'payments/methods_list.html', context)

@login_required
def payment_create(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, client=request.user)
    
    # Check if booking is ready for payment
    if booking.status not in ['quote_sent', 'pending_payment']:
        messages.error(request, 'This booking is not ready for payment.')
        return redirect('bookings:detail', pk=booking_id)
    
    # Check if quoted price is set
    if not booking.quoted_price:
        messages.error(request, 'No quote has been provided for this booking yet.')
        return redirect('bookings:detail', pk=booking_id)
    
    # Check if payment already exists
    if hasattr(booking, 'payment'):
        messages.info(request, 'A payment already exists for this booking.')
        return redirect('payments:detail', pk=booking.payment.pk)
    
    # Get active payment methods
    payment_methods = PaymentMethod.objects.filter(is_active=True)
    
    # Create a dictionary of payment method instructions for the template
    payment_instructions_dict = {}
    for method in payment_methods:
        payment_instructions_dict[method.name] = {
            'title': f'{method.get_name_display()} Instructions',
            'instructions': method.instructions,
            'help': get_transaction_help_text(method.name)
        }
    
    # Debug: print the dictionary to console
    print("Payment Instructions Dict:", payment_instructions_dict)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST, request.FILES)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.booking = booking
            payment.amount = booking.quoted_price
            payment.save()
            
            # Update booking status
            booking.status = 'pending_verification'
            booking.save()
            
            messages.success(request, 'Payment details submitted! Our team will verify your payment shortly.')
            return redirect('payments:detail', pk=payment.pk)
    else:
        form = PaymentForm()
    
    context = {
        'form': form,
        'booking': booking,
        'payment_methods': payment_methods,
        'payment_instructions_dict': payment_instructions_dict,
    }
    return render(request, 'payments/create.html', context)

def get_transaction_help_text(method_name):
    help_texts = {
        'bank_transfer': 'For bank transfers: Provide the bank reference number or transaction ID',
        'cryptocurrency': 'For cryptocurrency: Provide the transaction hash from your wallet',
        'paypal': 'For PayPal: Provide the PayPal transaction ID',
        'cash_app': 'For Cash App: Provide the confirmation code or transaction ID'
    }
    return help_texts.get(method_name, 'Please provide your transaction reference')

@login_required
def payment_detail(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    
    # Check permission
    if not (request.user == payment.booking.client or 
            request.user.is_staff or
            (hasattr(request.user, 'talent_profile') and request.user.talent_profile == payment.booking.talent)):
        messages.error(request, 'You do not have permission to view this payment.')
        return redirect('bookings:list')
    
    context = {
        'payment': payment,
    }
    return render(request, 'payments/detail.html', context)

@user_passes_test(lambda u: u.is_staff)
def payment_verify(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    
    if request.method == 'POST':
        form = PaymentVerificationForm(request.POST, instance=payment)
        if form.is_valid():
            payment = form.save(commit=False)
            if payment.status == 'verified':
                payment.verified_by = request.user
            payment.save()
            
            messages.success(request, f'Payment status updated to {payment.get_status_display()}')
            return redirect('payments:detail', pk=payment.pk)
    else:
        form = PaymentVerificationForm(instance=payment)
    
    context = {
        'form': form,
        'payment': payment,
    }
    return render(request, 'payments/verify.html', context)

@user_passes_test(lambda u: u.is_staff)
def pending_payments(request):
    payments = Payment.objects.filter(status='pending')
    context = {
        'payments': payments,
    }
    return render(request, 'payments/pending.html', context)