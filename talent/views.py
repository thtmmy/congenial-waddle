from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from users.models import TalentProfile
from .models import Favorite, Category
from .forms import TalentFilterForm

def talent_list(request):
    talents = TalentProfile.objects.filter(is_available=True).select_related('user').prefetch_related('images')
    
    form = TalentFilterForm(request.GET or None)
    
    if form.is_valid():
        category = form.cleaned_data.get('category')
        location = form.cleaned_data.get('location')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        is_available = form.cleaned_data.get('is_available')
        is_featured = form.cleaned_data.get('is_featured')
        
        if category:
            talents = talents.filter(category=category)
        if location:
            talents = talents.filter(location__icontains=location)
        if min_price:
            talents = talents.filter(base_fee__gte=min_price)
        if max_price:
            talents = talents.filter(base_fee__lte=max_price)
        if is_available is not None:
            talents = talents.filter(is_available=is_available)
        if is_featured:
            talents = talents.filter(is_featured=True)
    
    # Pagination
    paginator = Paginator(talents, 12)  # 12 talents per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'talents': page_obj,
        'categories': categories,
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'talent/list.html', context)

def talent_detail(request, pk):
    talent = get_object_or_404(
        TalentProfile.objects.select_related('user').prefetch_related('images'), 
        pk=pk
    )
    is_favorite = False
    
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, talent=talent).exists()
    
    # Get similar talents (same category)
    similar_talents = TalentProfile.objects.filter(
        category=talent.category,
        is_available=True
    ).exclude(pk=talent.pk).select_related('user').prefetch_related('images')[:4]
    
    context = {
        'talent': talent,
        'is_favorite': is_favorite,
        'similar_talents': similar_talents,
    }
    return render(request, 'talent/detail.html', context)

@login_required
def toggle_favorite(request, talent_id):
    talent = get_object_or_404(TalentProfile, id=talent_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, talent=talent)
    
    if not created:
        favorite.delete()
        messages.info(request, f'Removed {talent.stage_name} from favorites')
    else:
        messages.success(request, f'Added {talent.stage_name} to favorites')
    
    return redirect('talent:detail', pk=talent_id)

@login_required
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('talent', 'talent__user').prefetch_related('talent__images')
    
    context = {
        'favorites': favorites,
    }
    return render(request, 'talent/favorites.html', context)