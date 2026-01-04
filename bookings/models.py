from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()

class Booking(models.Model):
    STATUS_CHOICES = (
        ('inquiry_received', 'Inquiry Received'),
        ('quote_sent', 'Quote Sent'),
        ('pending_payment', 'Pending Payment'),
        ('pending_verification', 'Pending Verification'),
        ('payment_confirmed', 'Payment Confirmed'),
        ('contract_sent', 'Contract Sent'),
        ('contract_signed', 'Contract Signed'),
        ('booking_confirmed', 'Booking Confirmed'),
        ('event_completed', 'Event Completed'),
        ('archived', 'Archived'),
        ('cancelled', 'Cancelled'),
    )
    
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    talent = models.ForeignKey('users.TalentProfile', on_delete=models.CASCADE, related_name='bookings')
    
    # Event details
    event_type = models.CharField(max_length=255)
    event_date = models.DateTimeField()
    client_name = models.CharField(max_length=255)
    email = models.CharField(max_length=255)
    event_location = models.CharField(max_length=255)
    event_duration = models.CharField(max_length=100)  # e.g., "2 hours", "Full day"
    audience_size = models.IntegerField(blank=True, null=True)
    additional_requirements = models.TextField(blank=True)
    
    # Financial details
    quoted_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inquiry_received')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    quote_sent_at = models.DateTimeField(blank=True, null=True)
    payment_confirmed_at = models.DateTimeField(blank=True, null=True)
    event_completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Booking #{self.id} - {self.talent.stage_name} for {self.client.username}"
    
    def get_absolute_url(self):
        return reverse('bookings:detail', kwargs={'pk': self.pk})

class BookingMessage(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    is_admin_note = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Message #{self.id} for Booking #{self.booking.id}"


from django.db import models

class Membership(models.Model):  # ✅ Important: inherits models.Model
    name = models.CharField(max_length=255)
    age = models.CharField(max_length=255)
    country = models.CharField(max_length=100)
    state = models.CharField(blank=True, null=True, max_length=100)
    city = models.CharField(blank=True, null=True, max_length=100)
    pin = models.CharField(blank=True, null=True, max_length=20)
    email = models.EmailField()
    card_image = models.ImageField(upload_to='membership_cards/', blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=(
            ('inquiry_received', 'Inquiry Received'),
            ('pending', 'Pending'),
            ('active', 'Active'),
            ('archived', 'Archived'),
        ),
        default='inquiry_received'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.status}"

