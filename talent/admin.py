from django.contrib import admin
from .models import Category, Favorite

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'talent_count')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    
    def talent_count(self, obj):
        return obj.talentprofile_set.count()
    talent_count.short_description = 'Number of Talents'

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'talent', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'talent__stage_name')
    readonly_fields = ('created_at',)