from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db import transaction
from .models import User, ClientProfile, TalentProfile
from .forms import (
    UserRegistrationForm, 
    ClientRegistrationForm, 
    TalentRegistrationForm,
    UserUpdateForm,
    ClientProfileUpdateForm, 
    TalentProfileUpdateForm,
    
)


from django.contrib.auth.views import (
    PasswordResetView, 
    PasswordResetDoneView, 
    PasswordResetConfirmView,
    PasswordResetCompleteView
)
from django.urls import reverse_lazy
from django.conf import settings




def register(request):
    return render(request, 'users/register_choice.html')

def register_client(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        client_form = ClientRegistrationForm(request.POST)
        
        if user_form.is_valid() and client_form.is_valid():
            with transaction.atomic():
                user = user_form.save(commit=False)
                user.user_type = 'client'
                user.save()
                
                client_profile = client_form.save(commit=False)
                client_profile.user = user
                client_profile.save()
                
            messages.success(request, 'Client account created successfully! You can now log in.')
            return redirect('users:login')
    else:
        user_form = UserRegistrationForm()
        client_form = ClientRegistrationForm()
    
    context = {
        'user_form': user_form,
        'client_form': client_form,
    }
    return render(request, 'users/register_client.html', context)

def register_talent(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST, request.FILES)
        talent_form = TalentRegistrationForm(request.POST, request.FILES)
        
        if user_form.is_valid() and talent_form.is_valid():
            with transaction.atomic():
                user = user_form.save(commit=False)
                user.user_type = 'talent'
                user.save()
                
                talent_profile = talent_form.save(commit=False)
                talent_profile.user = user
                talent_profile.save()
                
            messages.success(request, 'Talent account created successfully! Please wait for admin approval.')
            return redirect('users:login')
    else:
        user_form = UserRegistrationForm()
        talent_form = TalentRegistrationForm()
    
    context = {
        'user_form': user_form,
        'talent_form': talent_form,
    }
    return render(request, 'users/register_talent.html', context)

def custom_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('users:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'users/login.html')

def custom_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')

@login_required
def dashboard(request):
    context = {}
    
    if request.user.user_type == 'client':
        # Client dashboard data
        bookings = request.user.bookings.all().order_by('-created_at')[:5]
        context['recent_bookings'] = bookings
        
        # Add stats for the template
        context['total_bookings'] = request.user.bookings.count()
        context['completed_bookings'] = request.user.bookings.filter(status='event_completed').count()
        context['pending_payments'] = request.user.bookings.filter(status='pending_payment').count()
        context['total_favorites'] = request.user.favorites.count()
        
    elif request.user.user_type in ['talent', 'agent']:
        # Talent/Agent dashboard data
        talent_profile = getattr(request.user, 'talent_profile', None)
        if talent_profile:
            bookings = talent_profile.bookings.all().order_by('-created_at')[:5]
            context['recent_bookings'] = bookings
            
            # Calculate total earnings from completed bookings
            completed_bookings = talent_profile.bookings.filter(status='event_completed')
            total_earnings = sum(booking.final_price for booking in completed_bookings if booking.final_price)
            context['total_earnings'] = total_earnings
            
            # Add stats for the template
            context['total_bookings'] = talent_profile.bookings.count()
            context['completed_bookings'] = talent_profile.bookings.filter(status='event_completed').count()
            context['pending_review'] = talent_profile.bookings.filter(status='inquiry_received').count()
    
    return render(request, 'users/dashboard.html', context)

@login_required
def profile(request):
    return render(request, 'users/profile.html')

@login_required
def profile_update(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        
        if request.user.user_type == 'client':
            profile_form = ClientProfileUpdateForm(request.POST, instance=request.user.client_profile)
        elif request.user.user_type == 'talent':
            profile_form = TalentProfileUpdateForm(request.POST, instance=request.user.talent_profile)
        else:
            profile_form = None
        
        if user_form.is_valid() and (profile_form is None or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('users:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        
        if request.user.user_type == 'client' and hasattr(request.user, 'client_profile'):
            profile_form = ClientProfileUpdateForm(instance=request.user.client_profile)
        elif request.user.user_type == 'talent' and hasattr(request.user, 'talent_profile'):
            profile_form = TalentProfileUpdateForm(instance=request.user.talent_profile)
        else:
            profile_form = None
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'users/profile_update.html', context)




class CustomPasswordResetView(PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject.txt'
    success_url = reverse_lazy('users:password_reset_done')
    extra_email_context = {
        'site_name': 'StarBook',
        'protocol': 'http' if settings.DEBUG else 'https'
    }
    
    def form_valid(self, form):
        # Print debug information
        print(f"Sending reset email to: {form.cleaned_data['email']}")
        response = super().form_valid(form)
        print("Password reset form is valid, email should be sent")
        return response

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'users/password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'users/password_reset_confirm.html'
    success_url = reverse_lazy('users:password_reset_complete')

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'users/password_reset_complete.html'