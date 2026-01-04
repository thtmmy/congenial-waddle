from django.contrib import admin
from .models import Booking, BookingMessage, Membership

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

@admin.register(BookingMessage)
class BookingMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'sender', 'is_admin_note', 'created_at')
    list_filter = ('is_admin_note', 'created_at')
    search_fields = ('booking__id', 'sender__username', 'message')
    readonly_fields = ('created_at',)


admin.site.register (Membership)