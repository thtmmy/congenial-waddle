from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

User = get_user_model()

class PaymentMethod(models.Model):
    METHOD_CHOICES = (
        ('bank_transfer', 'Bank Transfer'),
        ('cryptocurrency', 'Cryptocurrency'),
        ('paypal', 'PayPal'),
        ('cash_app', 'Cash App'),
    )
    
    name = models.CharField(max_length=20, choices=METHOD_CHOICES, unique=True)
    is_active = models.BooleanField(default=True)
    instructions = models.TextField(help_text="Payment instructions for users")
    account_details = models.TextField(help_text="Internal account details for admin reference")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.get_name_display()

class Payment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    )
    
    booking = models.OneToOneField('bookings.Booking', on_delete=models.CASCADE, related_name='payment')
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Payment details
    transaction_id = models.CharField(max_length=255, blank=True, help_text="Transaction ID/Hash/Reference")
    payer_name = models.CharField(max_length=255, blank=True)
    payer_email = models.CharField(max_length=255, blank=True)
    
    # Proof of payment
    proof_file = models.FileField(upload_to='payment_proofs/', blank=True, null=True)
    proof_description = models.TextField(blank=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='verified_payments')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment #{self.id} for Booking #{self.booking.id}"
    
    def get_absolute_url(self):
        return reverse('payments:detail', kwargs={'pk': self.pk})
    
    def save(self, *args, **kwargs):
        # Update booking status when payment is verified
        if self.status == 'verified' and not self.verified_at:
            self.verified_at = timezone.now()
            self.booking.status = 'payment_confirmed'
            self.booking.save()
        
        super().save(*args, **kwargs)