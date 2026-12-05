from django.contrib import admin
from .models import Destination, ItineraryDay, Tour, TourImage, Enquiry, SiteSettings

@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
class ItineraryDayInline(admin.TabularInline):
    model = ItineraryDay
    extra = 1
    fields = ('day_number', 'title', 'description')
class TourImageInline(admin.TabularInline):
    model = TourImage
    extra = 1
    fields = ('image', 'alt_text', 'display_order')
    

@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('title', 'destination', 'price', 'days', 'is_active')
    list_filter = ('is_active', 'destination')
    search_fields = ('title', 'destination__name')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ItineraryDayInline, TourImageInline]

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'tour', 'phone', 'email', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'tour')
    list_editable = ('status',)
    search_fields = ('name', 'email', 'phone', 'tour__title')
    readonly_fields = ('created_at',)

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False


