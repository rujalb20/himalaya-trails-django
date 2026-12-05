from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from website.models import Destination, Tour, ItineraryDay, TourImage, SiteSettings


class Command(BaseCommand):
    help = "Seeds demo destinations, tours, itineraries, gallery images, and site settings."

    DEMO_IMAGES = ["himalaya1.jpg", "valley1.jpg", "trekking1.jpg", "snowmountain.jpg", "mountainlake.jpg", "mountaincamp.jpg",]

    def attach_image(self, instance, field_name, filename):
        """Attaches a local file from media/ to an ImageField if not already set."""
        if getattr(instance, field_name):
            return

        image_path = Path(settings.MEDIA_ROOT) / filename
        if not image_path.exists():
            self.stdout.write(
                self.style.WARNING(f"Missing demo image: {image_path}")
            )
            return

        with image_path.open("rb") as img_file:
            getattr(instance, field_name).save(
                filename,
                File(img_file),
                save=True,
            )

    def handle(self, *args, **options):
        # 1. Site Settings (Singleton)
        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                "site_name": "Himalaya Trails",
                "contact_email": "hello@himalayatrails.com",
                "phone_number": "+91 98765 43210",
                "address": "Mall Road, Manali, Himachal Pradesh 175131",
                "hero_heading": "Explore the Majestic Himalayas",
                "hero_description": (
                    "Curated mountain treks, scenic valley expeditions, and cultural journeys "
                    "led by experienced local guides across Manali, Kashmir, and Ladakh."
                ),
            },
        )

        # 2. Destinations
        destinations_data = [
            {
                "name": "Manali",
                "description": (
                    "Nestled in the Kullu Valley, Manali offers snow-dusted peaks, pine forests, "
                    "Solang Valley adventures, and high-altitude passes."
                ),
                "image": self.DEMO_IMAGES[0],
            },
            {
                "name": "Kashmir",
                "description": (
                    "Famous for serene houseboats on Dal Lake, alpine meadows in Gulmarg, "
                    "and pine-lined valleys in Pahalgam."
                ),
                "image": self.DEMO_IMAGES[1],
            },
            {
                "name": "Ladakh",
                "description": (
                    "A high-altitude desert of turquoise lakes, ancient monasteries, dramatic mountain "
                    "passes, and star-filled skies."
                ),
                "image": self.DEMO_IMAGES[2],
            },
        ]

        destinations = {}
        for item in destinations_data:
            dest, _ = Destination.objects.update_or_create(
                slug=slugify(item["name"]),
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "is_active": True,
                },
            )
            self.attach_image(dest, "cover_image", item["image"])
            destinations[item["name"]] = dest

        # 3. Tours, Itineraries, and Gallery Images
        tours_data = [
            {
                "title": "Manali & Solang Valley Alpine Escape",
                "destination": destinations["Manali"],
                "price": "12999.00",
                "days": 4,
                "cover_image": self.DEMO_IMAGES[0],
                "description": (
                    "Experience the best of Himachal with guided walks through Old Manali, "
                    "adventure activities at Solang Valley, and panoramic views from Atal Tunnel."),
                "inclusions": ("3 nights hotel accommodation\n"
                               "Daily breakfast\n"
                               "Private sightseeing transfers\n"
                               "Solang Valley excursion\n"
                               "All applicable taxes" ),
                "itinerary": [
                    (1, "Arrival in Manali & Local Sightseeing", "Check into your mountain stay and explore Hadimba Temple and Mall Road."),
                    (2, "Solang Valley & Atal Tunnel Excursion", "Full-day trip to Solang Valley with optional paragliding and snow point views."),
                    (3, "Naggar Castle & Jana Waterfall", "Scenic drive through apple orchards to historic Naggar Castle and Jana Waterfall."),
                    (4, "Departure from Manali", "Morning breakfast with valley views followed by drop-off for your onward journey."),
                ],
                "gallery": [
                    (self.DEMO_IMAGES[0], "Snow-capped mountains overlooking Manali valley"),
                    (self.DEMO_IMAGES[3], "Snow mountain peak near Solang Valley"),
                ],
            },
            {
                "title": "Kashmir Paradise Valley Retreat",
                "destination": destinations["Kashmir"],
                "price": "18500.00",
                "days": 5,
                "cover_image": self.DEMO_IMAGES[1],
                "description": (
                    "Glide across Dal Lake on a traditional Shikara, ride the Gulmarg Gondola, "
                    "and unwind beside the Lidder River in Pahalgam."
                ),
                "inclusions": ("4 nights accommodation\n"
                               "Daily breakfast\n"
                               "Dal Lake Shikara ride\n"
                               "Gulmarg sightseeing\n"
                               "Pahalgam sightseeing transfers" ),
                "itinerary": [
                    (1, "Srinagar Arrival & Dal Lake Shikara Ride", "Check into a traditional houseboat and enjoy a sunset Shikara cruise."),
                    (2, "Gulmarg Meadow & Gondola Ride", "Day trip to Gulmarg for panoramic views of Apharwat Peak."),
                    (3, "Drive to Pahalgam via Pampore", "Stop by saffron fields en route to the lush valleys of Pahalgam."),
                    (4, "Betaab Valley & Aru Valley Tour", "Explore crystal-clear mountain streams and alpine meadows."),
                    (5, "Return to Srinagar & Departure", "Morning visit to Mughal Gardens before airport transfer."),
                ],
                "gallery": [
                    (self.DEMO_IMAGES[1], "Lush alpine valley in Kashmir"),
                    (self.DEMO_IMAGES[4], "Serene mountain lake surrounded by peaks"),
                ],
            },
            {
                "title": "Ladakh Pangong & Nubra Expedition",
                "destination": destinations["Ladakh"],
                "price": "24999.00",
                "days": 6,
                "cover_image": self.DEMO_IMAGES[2],
                "description": (
                    "Cross Khardung La into Nubra Valley, camp beside the changing colors of Pangong Tso, "
                    "and discover centuries-old Buddhist monasteries."
                ),
                "inclusions": ("5 nights accommodation\n"
                               "Daily breakfast\n"
                               "Nubra Valley excursion\n"
                               "Pangong Lake visit\n"
                               "Airport transfers"),
                "itinerary": [
                    (1, "Arrival in Leh & Acclimatization", "Rest and acclimatize to high altitude with an evening walk in Leh Market."),
                    (2, "Sham Valley & Magnetic Hill", "Visit Sangam confluence, Gurudwara Pathar Sahib, and Hall of Fame."),
                    (3, "Leh to Nubra Valley via Khardung La", "Drive across one of the world's highest motorable passes to Hunder sand dunes."),
                    (4, "Nubra to Pangong Lake via Shyok", "Scenic drive along the Shyok River to the shores of Pangong Tso."),
                    (5, "Pangong Sunrise & Return to Leh", "Watch sunrise over the lake and cross Chang La back to Leh."),
                    (6, "Departure from Leh", "Early morning transfer to Leh airport with unforgettable memories."),
                ],
                "gallery": [
                    (self.DEMO_IMAGES[2], "High-altitude trekking trail in Ladakh"),
                    (self.DEMO_IMAGES[5], "Mountain camp under clear Himalayan skies"),
                ],
            },
        ]

        for tour_item in tours_data:
            tour, _ = Tour.objects.update_or_create(
                slug=slugify(tour_item["title"]),
                defaults={
                    "destination": tour_item["destination"],
                    "inclusions": tour_item["inclusions"],
                    "title": tour_item["title"],
                    "description": tour_item["description"],
                    "price": tour_item["price"],
                    "days": tour_item["days"],
                    "is_active": True,
                },
            )
            self.attach_image(tour, "cover_image", tour_item["cover_image"])

            # Seed Itinerary Days
            for day_num, day_title, day_desc in tour_item["itinerary"]:
                ItineraryDay.objects.update_or_create(
                    tour=tour,
                    day_number=day_num,
                    defaults={
                        "title": day_title,
                        "description": day_desc,
                    },
                )

            # Seed Tour Gallery Images
            for order, (img_filename, alt_text) in enumerate(tour_item["gallery"], start=1):
                gallery_item, _ = TourImage.objects.update_or_create(
                    tour=tour,
                    display_order=order,
                    defaults={"alt_text": alt_text},
                )
                self.attach_image(gallery_item, "image", img_filename)

        self.stdout.write(
            self.style.SUCCESS("Demo destinations, tours, itineraries, and images seeded successfully!")
        )
