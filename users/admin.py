from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ClientProfile, TalentProfile, TalentImage

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_verified', 'is_staff')
    list_filter = ('user_type', 'is_verified', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('user_type', 'phone', 'profile_picture', 'bio', 'is_verified')
        }),
    )

@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'industry')
    search_fields = ('user__username', 'user__email', 'company')

class TalentImageInline(admin.TabularInline):
    model = TalentImage
    extra = 1

@admin.register(TalentProfile)
class TalentProfileAdmin(admin.ModelAdmin):
    list_display = ('stage_name', 'user', 'category', 'base_fee', 'location', 'is_featured', 'is_available')
    list_filter = ('category', 'is_featured', 'is_available')
    search_fields = ('stage_name', 'user__username', 'location')
    inlines = [TalentImageInline]

admin.site.register(User, CustomUserAdmin)