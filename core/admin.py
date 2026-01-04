from django.contrib import admin
from django.contrib.auth.models import Group
from django.utils.html import format_html

# Import all models
from users.models import User, ClientProfile, TalentProfile, TalentImage
from bookings.models import Booking, BookingMessage
from payments.models import Payment, PaymentMethod
from talent.models import Category, Favorite

# Unregister Group if you don't need it
admin.site.unregister(Group)

# User Admin
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_verified', 'is_staff', 'date_joined')
    list_filter = ('user_type', 'is_verified', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    readonly_fields = ('date_joined', 'last_login')
    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'profile_picture', 'bio')
        }),
        ('Account Type', {
            'fields': ('user_type',)
        }),
        ('Permissions', {
            'fields': ('is_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    actions = ['verify_users', 'deactivate_users']
    
    def verify_users(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} users have been verified.')
    verify_users.short_description = "Verify selected users"
    
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} users have been deactivated.')
    deactivate_users.short_description = "Deactivate selected users"

# Client Profile Admin
@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'industry', 'website')
    list_filter = ('industry',)
    search_fields = ('user__username', 'user__email', 'company', 'industry')

# Talent Image Inline
class TalentImageInline(admin.TabularInline):
    model = TalentImage
    extra = 1
    fields = ('image', 'is_primary', 'caption')

# Talent Profile Admin
@admin.register(TalentProfile)
class TalentProfileAdmin(admin.ModelAdmin):
    list_display = ('stage_name', 'user', 'category', 'base_fee', 'location', 'is_featured', 'is_available')
    list_filter = ('category', 'is_featured', 'is_available', 'created_at')
    search_fields = ('stage_name', 'user__username', 'user__email', 'location')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_featured', 'is_available', 'base_fee')
    inlines = [TalentImageInline]
    fieldsets = (
        (None, {
            'fields': ('user', 'stage_name', 'category', 'bio')
        }),
        ('Professional Details', {
            'fields': ('base_fee', 'location', 'is_featured', 'is_available')
        }),
        ('Social Media', {
            'fields': ('instagram', 'twitter', 'youtube')
        }),
    )
    actions = ['feature_talents', 'unfeature_talents', 'make_available', 'make_unavailable']
    
    def feature_talents(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} talents have been featured.')
    feature_talents.short_description = "Feature selected talents"
    
    def unfeature_talents(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f'{updated} talents have been unfeatured.')
    unfeature_talents.short_description = "Unfeature selected talents"
    
    def make_available(self, request, queryset):
        updated = queryset.update(is_available=True)
        self.message_user(request, f'{updated} talents are now available for bookings.')
    make_available.short_description = "Make selected talents available"
    
    def make_unavailable(self, request, queryset):
        updated = queryset.update(is_available=False)
        self.message_user(request, f'{updated} talents are now unavailable for bookings.')
    make_unavailable.short_description = "Make selected talents unavailable"

# Booking Admin
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'talent', 'event_type', 'event_date', 'status', 'quoted_price', 'created_at')
    list_filter = ('status', 'event_type', 'created_at', 'event_date')
    search_fields = ('client__username', 'talent__stage_name', 'event_type', 'event_location')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status', 'quoted_price')
    fieldsets = (
        ('Booking Information', {
            'fields': ('client', 'talent', 'status')
        }),
        ('Event Details', {
            'fields': ('event_type', 'event_date', 'event_location', 'event_duration', 'audience_size', 'additional_requirements')
        }),
        ('Financial Details', {
            'fields': ('quoted_price', 'final_price')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'quote_sent_at', 'payment_confirmed_at', 'event_completed_at')
        }),
    )
    actions = ['send_quotes', 'mark_as_completed', 'cancel_bookings']
    
    def send_quotes(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='quote_sent', quote_sent_at=timezone.now())
        self.message_user(request, f'Quotes sent for {updated} bookings.')
    send_quotes.short_description = "Send quotes for selected bookings"
    
    def mark_as_completed(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='event_completed', event_completed_at=timezone.now())
        self.message_user(request, f'{updated} bookings marked as completed.')
    mark_as_completed.short_description = "Mark selected bookings as completed"
    
    def cancel_bookings(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} bookings have been cancelled.')
    cancel_bookings.short_description = "Cancel selected bookings"

# Booking Message Admin
@admin.register(BookingMessage)
class BookingMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'sender', 'is_admin_note', 'created_at')
    list_filter = ('is_admin_note', 'created_at')
    search_fields = ('booking__id', 'sender__username', 'message')
    readonly_fields = ('created_at',)

# Payment Admin
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'payment_method', 'amount', 'status', 'submitted_at', 'verified_by')
    list_filter = ('status', 'payment_method', 'submitted_at', 'verified_at')
    search_fields = ('booking__id', 'transaction_id', 'payer_name', 'payer_email')
    readonly_fields = ('submitted_at', 'verified_at')
    list_editable = ('status',)
    actions = ['mark_as_verified', 'mark_as_rejected']
    
    def mark_as_verified(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='verified', verified_by=request.user, verified_at=timezone.now())
        # Update corresponding booking status
        for payment in queryset:
            payment.booking.status = 'payment_confirmed'
            payment.booking.save()
        self.message_user(request, f'{updated} payments marked as verified.')
    mark_as_verified.short_description = "Mark selected payments as verified"
    
    def mark_as_rejected(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='rejected', verified_by=request.user, verified_at=timezone.now())
        self.message_user(request, f'{updated} payments marked as rejected.')
    mark_as_rejected.short_description = "Mark selected payments as rejected"

# Payment Method Admin
@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    list_editable = ('is_active',)

# Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_active',)

# Favorite Admin
@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'talent', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'talent__stage_name')
    readonly_fields = ('created_at',)

# Talent Image Admin
@admin.register(TalentImage)
class TalentImageAdmin(admin.ModelAdmin):
    list_display = ('talent', 'image', 'is_primary', 'uploaded_at')
    list_filter = ('is_primary', 'uploaded_at')
    search_fields = ('talent__stage_name', 'caption')
    list_editable = ('is_primary',)