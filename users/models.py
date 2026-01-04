from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('client', 'Client'),
        ('talent', 'Talent'),
        ('agent', 'Agent'),
        ('admin', 'Admin'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='client')
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.user_type})"

class ClientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    company = models.CharField(max_length=255, blank=True)
    industry = models.CharField(max_length=255, blank=True)
    website = models.URLField(blank=True)
    
    def __str__(self):
        return f"Client: {self.user.get_full_name() or self.user.username}"

class TalentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='talent_profile')
    
    CATEGORY_CHOICES = (
        ('actor', 'Actor'),
        ('musician', 'Musician'),
        ('influencer', 'Influencer'),
        ('speaker', 'Speaker'),
        ('athlete', 'Athlete'),
        ('comedian', 'Comedian'),
        ('model', 'Model'),
        ('other', 'Other'),
    )
    
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    stage_name = models.CharField(max_length=255)
    bio = models.TextField()
    base_fee = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=255)
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    
    # Social media
    instagram = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.stage_name

class TalentImage(models.Model):
    talent = models.ForeignKey(TalentProfile, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='talent_images/')
    is_primary = models.BooleanField(default=False)
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Image for {self.talent.stage_name}"