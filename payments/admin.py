from django.contrib import admin
from .models import Payment, PaymentMethod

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

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    list_editable = ('is_active',)