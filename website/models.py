from django.db import models
from django.utils.text import slugify
class Destination(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    cover_image = models.ImageField(upload_to='destinations/')
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name  

class Tour(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT, related_name='tours')
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    inclusions = models.TextField(blank=True, help_text="Enter each inclusion on a new line (e.g., Hotel pickup, Lunch, Entry tickets).")

    price = models.DecimalField(max_digits=10, decimal_places=2)
    days = models.PositiveIntegerField()
    cover_image = models.ImageField(upload_to='tours/')
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        base_slug = slugify(self.slug) if self.slug else slugify(self.title)
        slug = base_slug
        counter = 1     
        while Tour.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        self.slug = slug  
        super().save(*args, **kwargs)

    def get_inclusions_list(self):
        """Splits the text field by newlines into a clean list for templates."""
        if not self.inclusions:
            return []
        return [item.strip() for item in self.inclusions.splitlines() if item.strip()]

    def __str__(self):
        return f"{self.title} ({self.destination.name})" 

class ItineraryDay(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='itinerary_days')
    day_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField()
    class Meta:
        ordering = ['day_number']
        constraints = [ models.UniqueConstraint( fields=['tour', 'day_number'],name='unique_tour_day_number')]
    def __str__(self):
        return f"{self.tour.title} - Day {self.day_number}: {self.title}"

class TourImage(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='tours/gallery/')
    alt_text = models.CharField(max_length=255, blank=True, help_text="Describe what is shown in the image for screen readers (leave blank only if purely decorative).")
    display_order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['display_order']
    def __str__(self):
        return f"{self.tour.title} - Image {self.display_order}"

class Enquiry(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONTACTED = 'contacted', 'Contacted'
        CONFIRMED = 'confirmed', 'Confirmed'
    tour = models.ForeignKey(Tour, on_delete=models.SET_NULL, null=True, blank=True, related_name='enquiries')
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name_plural = "Enquiries"
        ordering = ['-created_at']
    def __str__(self):
        tour_name = self.tour.title if self.tour else "General Enquiry"
        return f"{self.name} - {tour_name} ({self.get_status_display()})"

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="Himalaya Trails")
    logo = models.ImageField(upload_to='branding/', blank=True, null=True)
    contact_email = models.EmailField(default="info@himalayatrails.com")
    phone_number = models.CharField(max_length=20, default="+91 98765 43210")
    address = models.TextField(blank=True)
    hero_heading = models.CharField(max_length=200, default="Explore the Majestic Himalaya")
    hero_description = models.TextField(default="Curated trekking and mountain tour packages designed for unforgettable adventures.")
    class Meta:
        verbose_name = "Site Settings" 
        verbose_name_plural = "Site Settings"
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
    def __str__(self):
        return self.site_name           


