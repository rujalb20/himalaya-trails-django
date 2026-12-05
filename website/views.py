from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Destination, Tour, SiteSettings
from .forms import EnquiryForm

def home(request):
    site_settings = SiteSettings.load()
    destinations = Destination.objects.filter(is_active=True)[:6]
    popular_tours = (
        Tour.objects.filter(is_active=True, destination__is_active=True)
        .select_related('destination')[:6]
    )
    context = {
        'site_settings': site_settings,
        'destinations': destinations,
        'popular_tours': popular_tours,
    }
    return render(request, 'website/home.html', context)
def tour_list(request):
    tours = Tour.objects.filter(
        is_active=True,
        destination__is_active=True,
    ).select_related('destination')
    destinations = Destination.objects.filter(is_active=True)
    selected_destination = request.GET.get('destination', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    days = request.GET.get('days', '').strip()
    if selected_destination:
        tours = tours.filter(destination__slug=selected_destination)
    if max_price.isdigit():
        tours = tours.filter(price__lte=int(max_price))
    if days.isdigit():
        tours = tours.filter(days__lte=int(days))
    context = {
        'tours': tours,
        'destinations': destinations,
        'selected_destination': selected_destination,
        'max_price': max_price,
        'days': days,
    }
    return render(request, 'website/tour_list.html', context)
def tour_detail(request, slug):
    tour = get_object_or_404(
        Tour.objects.select_related('destination').prefetch_related('itinerary_days', 'images'),
        slug=slug,
        is_active=True,
        destination__is_active=True,
    )
    if request.method == 'POST':
        form = EnquiryForm(request.POST, lock_tour=True)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.tour = tour
            enquiry.save()
            messages.success(request, f"Thank you! Your enquiry for {tour.title} has been submitted.")
            return redirect('tour_detail', slug=tour.slug)
    else:
        form = EnquiryForm(lock_tour=True)
    context = {
        'tour': tour,
        'itinerary_days': tour.itinerary_days.all(),
        'gallery_images': tour.images.all(),
        'form': form,
    }
    return render(request, 'website/tour_detail.html', context)
def enquiry_submit(request):
    initial_data = {}
    tour_slug = request.GET.get('tour')
    if tour_slug:
        tour = Tour.objects.filter(
            slug=tour_slug,
            is_active=True,
            destination__is_active=True,
        ).first()
        if tour:
            initial_data['tour'] = tour
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your enquiry has been received! Our team will contact you shortly.")
            return redirect('enquiry')
    else:
        form = EnquiryForm(initial=initial_data)
    return render(request, 'website/enquiry.html', {'form': form})
def about(request):
    site_settings = SiteSettings.load()
    return render(request, 'website/about.html', {'site_settings': site_settings})
def contact(request):
    site_settings = SiteSettings.load()
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for reaching out! We will get back to you soon.")
            return redirect('contact')
    else:
        form = EnquiryForm()
    context = {
        'site_settings': site_settings,
        'form': form,
    }
    return render(request, 'website/contact.html', context)

