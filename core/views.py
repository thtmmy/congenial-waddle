from django.shortcuts import render

from users.models import TalentProfile

def home(request):
    featured_talents = TalentProfile.objects.filter(is_featured=True, is_available=True)[:8]
    context = {
        'featured_talents': featured_talents,
    }
    return render(request, 'core/home.html', context)

def how_it_works(request):
    return render(request, 'core/how_it_works.html')

def about(request):
    return render(request, 'core/about.html')

def contact(request):
    return render(request, 'core/contact.html')

def testimonials(request):
    return render(request, 'core/testimonials.html')