import uuid
from decimal import Decimal
from datetime import time, datetime, timezone, timedelta
from sqlalchemy.orm import Session

from app.models.restaurant import (
    Restaurant,
    RestaurantOperatingHour,
    VendorMembership,
    RestaurantBusStopAssociation,
)
from app.models.menu import MenuCategory, MenuItem
from app.models.order import FoodOrder, FoodOrderItem, OrderStatusHistory
from app.models.review import RestaurantReview
from app.core.security import hash_pickup_code


# Vidyashilp University Founding Campus Reference Coordinates
# Address: #125, Bettenahalli, Kundana Hobli, Chapparkallu Road, Bengaluru, Karnataka – 562110
VU_CAMPUS_LAT = Decimal("13.206400")
VU_CAMPUS_LNG = Decimal("77.585500")

# Predefined platform user IDs for consistent demo evaluation
TEST_STUDENT_ALEX_ID = uuid.UUID("11111111-1111-4111-a111-111111111111")
TEST_STUDENT_MAYA_ID = uuid.UUID("22222222-2222-4222-a222-222222222222")
TEST_ADMIN_SARAH_ID = uuid.UUID("88888888-8888-4888-a888-888888888888")
TEST_VENDOR_CHEF_ID = uuid.UUID("77777777-7777-4777-a777-777777777777")


# 12 Detailed Restaurants (4 Inside Campus, 8 Outside Nearby Vidyashilp University)
RESTAURANTS_DATA = [
    # --- INSIDE CAMPUS (4) ---
    {
        "id": uuid.UUID("a1111111-1111-4111-b111-111111111111"),
        "name": "Vidyashilp Central Canteen (Annapoorna Hall)",
        "slug": "vidyashilp-central-canteen",
        "description": "Founding campus primary dining hall serving nutritious South Indian tiffins, authentic Karnataka thalis, and daily student specials.",
        "cuisine_type": "South Indian & Thalis",
        "location": "Ground Floor, Main Academic Block, Vidyashilp University",
        "category": "INSIDE_CAMPUS",
        "address": "#125, Bettenahalli, Kundana Hobli, Chapparkallu Road, Bengaluru – 562110",
        "latitude": Decimal("13.206400"),
        "longitude": Decimal("77.585500"),
        "distance_km": Decimal("0.00"),
        "price_range": "₹40 - ₹130",
        "dietary_categories": "VEG, NON_VEG",
        "pickup_instructions": "Self-service counter pickup at Main Academic Block Canteen, Counter 1.",
        "contact_phone": "+91 80 2345 6701",
        "contact_email": "canteen@vidyashilp.edu.in",
        "rating": Decimal("4.80"),
        "review_count": 42,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 10,
        "categories": [
            {
                "name": "Breakfast & Tiffins",
                "items": [
                    {"name": "Bidadi Thatte Idli (2 Pcs with Butter)", "price": Decimal("50.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Steamed plate idlis served with red coconut chutney and dollop of white butter."},
                    {"name": "Ghee Masala Dosa", "price": Decimal("75.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Golden crispy fermented crepe roasted in pure ghee with spiced potato palya."},
                    {"name": "Crispy Medu Vada (2 Pcs)", "price": Decimal("45.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Crispy deep-fried lentil fritters served with hot vegetable sambar."},
                    {"name": "Rava Idli with Sagu", "price": Decimal("55.00"), "dietary": "VEG", "time": 8, "spice": "MILD", "desc": "Steamed semolina cakes tempered with mustard, cashews, and coriander."},
                    {"name": "Khara Bath (Upma)", "price": Decimal("40.00"), "dietary": "VEG", "time": 5, "spice": "MEDIUM", "desc": "Spiced semolina porridge with mixed vegetables and curry leaves."},
                    {"name": "Kesari Bath", "price": Decimal("40.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Sweet saffron-infused semolina pudding with dry fruits and ghee."},
                ]
            },
            {
                "name": "Student Meals & Combos",
                "items": [
                    {"name": "Vidyashilp Special Veg Thali", "price": Decimal("110.00"), "dietary": "VEG", "time": 12, "spice": "MEDIUM", "desc": "3 Phulkas, rice, sambar, rasam, 2 veg curries, papad, curd, and sweet."},
                    {"name": "Mini South Indian Meal", "price": Decimal("85.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Steamed rice, Karnataka sambar, rasam, palya, pickle, and butter milk."},
                    {"name": "Chicken Curry Rice Combo", "price": Decimal("130.00"), "dietary": "NON_VEG", "time": 15, "spice": "SPICY", "desc": "Homestyle Karnataka chicken curry served with steamed basmati rice and boiled egg."},
                    {"name": "Chapati Meals with Veg Korma", "price": Decimal("75.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "3 Soft whole-wheat chapatis with rich vegetable korma and salad."},
                    {"name": "Curd Rice with Tadka", "price": Decimal("50.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Cool tempered curd rice with pomegranate pearls, mustard, and green chillies."},
                ]
            },
            {
                "name": "Beverages & Refreshers",
                "items": [
                    {"name": "Authentic South Indian Filter Coffee", "price": Decimal("25.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Freshly brewed chicory blend decoction with frothy whole milk in steel tumbler."},
                    {"name": "Masala Chai with Ginger & Cardamom", "price": Decimal("20.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Strong brewed Assam tea infused with fresh crushed ginger and green cardamom."},
                    {"name": "Spiced Masala Buttermilk (Majjige)", "price": Decimal("25.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Refreshing churned yogurt cooler seasoned with ginger, curry leaves, and cumin."},
                    {"name": "Fresh Sweet Lime (Mosambi) Juice", "price": Decimal("50.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Cold pressed fresh sweet lime juice with mint sprig."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("a2222222-2222-4222-b222-222222222222"),
        "name": "Shilp Café & Artisan Bakery",
        "slug": "shilp-cafe-bakery",
        "description": "Student lounge café serving specialty espresso, cold brews, artisan sourdough sandwiches, and fresh baked desserts.",
        "cuisine_type": "Café, Bakery & Continental",
        "location": "Student Recreation Center, Block B, Vidyashilp University",
        "category": "INSIDE_CAMPUS",
        "address": "Block B Terrace Lounge, Vidyashilp University, Bettenahalli – 562110",
        "latitude": Decimal("13.206700"),
        "longitude": Decimal("77.585900"),
        "distance_km": Decimal("0.05"),
        "price_range": "₹50 - ₹180",
        "dietary_categories": "VEG, VEGAN",
        "pickup_instructions": "Pickup at Block B Café Express Counter, First Floor.",
        "contact_phone": "+91 80 2345 6702",
        "contact_email": "shilpcafe@vidyashilp.edu.in",
        "rating": Decimal("4.70"),
        "review_count": 29,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 10,
        "categories": [
            {
                "name": "Coffee & Artisan Brews",
                "items": [
                    {"name": "Iced Vanilla Cold Brew", "price": Decimal("110.00"), "dietary": "VEGAN", "time": 5, "spice": "MILD", "desc": "18-hour slow steeped Arabica coffee infused with Madagascar vanilla bean."},
                    {"name": "Classic Hot Cappuccino", "price": Decimal("90.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Rich espresso shot topped with velvety steamed milk foam and cocoa dusting."},
                    {"name": "Hazelnut Latte", "price": Decimal("115.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Espresso and steamed milk with toasted hazelnut syrup."},
                    {"name": "Matcha Green Tea Latte", "price": Decimal("130.00"), "dietary": "VEG", "time": 6, "spice": "MILD", "desc": "Ceremonial Japanese matcha whisked with warm oat milk and agave nectar."},
                ]
            },
            {
                "name": "Sandwiches, Wraps & Bites",
                "items": [
                    {"name": "Paneer Tikka Grilled Focaccia", "price": Decimal("130.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Tandoori spiced cottage cheese, bell peppers, mint chutney on toasted focaccia."},
                    {"name": "Cheese & Corn Toasted Sandwich", "price": Decimal("95.00"), "dietary": "VEG", "time": 8, "spice": "MILD", "desc": "Melty mozzarella, sweet corn kernels, and herbs on golden toasted multi-grain bread."},
                    {"name": "Penne Pasta in Creamy Alfredo", "price": Decimal("150.00"), "dietary": "VEG", "time": 15, "spice": "MILD", "desc": "Durum wheat penne in rich garlic parmesan cream sauce with sauteed broccoli."},
                    {"name": "Crispy Peri Peri Potato Fries", "price": Decimal("75.00"), "dietary": "VEGAN", "time": 8, "spice": "SPICY", "desc": "Golden crinkle-cut fries tossed in spicy African peri peri seasoning."},
                    {"name": "Veggie Supreme Burger", "price": Decimal("120.00"), "dietary": "VEG", "time": 12, "spice": "MEDIUM", "desc": "Crispy potato-pea patty, cheddar slice, crunchy lettuce, and chipotle mayo in sesame bun."},
                ]
            },
            {
                "name": "Bakes & Patisserie",
                "items": [
                    {"name": "Warm Belgian Chocolate Brownie", "price": Decimal("85.00"), "dietary": "VEG", "time": 4, "spice": "MILD", "desc": "Fudgy dark chocolate brownie with melted chocolate core and walnut crunch."},
                    {"name": "Butter Croissant", "price": Decimal("70.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Flaky, layered French pastry baked fresh with churned butter."},
                    {"name": "Blueberry Crumble Muffin", "price": Decimal("65.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Soft vanilla cake muffin filled with wild blueberry compote."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("a3333333-3333-4333-b333-333333333333"),
        "name": "The Green Bowl & Fresh Juices",
        "slug": "the-green-bowl",
        "description": "Healthy campus salad bar serving power grain bowls, protein wraps, fresh cold-pressed smoothies, and detox juices.",
        "cuisine_type": "Healthy Salads & Bowls",
        "location": "Sports Pavilion Food Kiosk, Vidyashilp University",
        "category": "INSIDE_CAMPUS",
        "address": "Campus Sports Complex Pavilion, Vidyashilp University, Bettenahalli – 562110",
        "latitude": Decimal("13.206100"),
        "longitude": Decimal("77.584800"),
        "distance_km": Decimal("0.10"),
        "price_range": "₹60 - ₹160",
        "dietary_categories": "VEG, VEGAN",
        "pickup_instructions": "Collect order at Sports Pavilion Outdoor Kiosk.",
        "contact_phone": "+91 80 2345 6703",
        "contact_email": "greenbowl@vidyashilp.edu.in",
        "rating": Decimal("4.65"),
        "review_count": 19,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 8,
        "categories": [
            {
                "name": "Protein & Grain Bowls",
                "items": [
                    {"name": "Quinoa Sprout & Avocado Bowl", "price": Decimal("140.00"), "dietary": "VEGAN", "time": 8, "spice": "MILD", "desc": "Organic white quinoa, mixed sprouted beans, hass avocado, cherry tomatoes, and lemon tahini."},
                    {"name": "Mediterranean Chickpea Salad", "price": Decimal("120.00"), "dietary": "VEGAN", "time": 6, "spice": "MILD", "desc": "Tender boiled kabuli chana, cucumber, bell peppers, kalamata olives, and olive oil dressing."},
                    {"name": "Paneer Protein Power Bowl", "price": Decimal("150.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Grilled herb paneer cubes, brown rice, sauteed corn, edamame, and balsamic glaze."},
                    {"name": "Rainbow Fruit Crunch Bowl", "price": Decimal("100.00"), "dietary": "VEGAN", "time": 5, "spice": "MILD", "desc": "Fresh seasonal diced fruits topped with chia seeds, pumpkin seeds, and honey drizzle."},
                ]
            },
            {
                "name": "Cold-Pressed Juices & Smoothies",
                "items": [
                    {"name": "ABC Detox Booster (Apple, Beetroot, Carrot)", "price": Decimal("75.00"), "dietary": "VEGAN", "time": 4, "spice": "MILD", "desc": "Pure cold-pressed juice without added sugar, packed with vitamins and antioxidants."},
                    {"name": "Hydrating Watermelon Mint Splash", "price": Decimal("60.00"), "dietary": "VEGAN", "time": 3, "spice": "MILD", "desc": "Fresh sweet watermelon juice muddled with garden mint and rock salt."},
                    {"name": "Berry Banana Protein Smoothie", "price": Decimal("125.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Strawberries, blueberries, ripe banana, and whey protein blended with Greek yogurt."},
                    {"name": "Pure Tender Coconut Water", "price": Decimal("50.00"), "dietary": "VEGAN", "time": 2, "spice": "MILD", "desc": "Freshly cut Karnataka coconut water served chilled with soft pulp."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("a4444444-4444-4444-b444-444444444444"),
        "name": "Dragon Wok Express",
        "slug": "dragon-wok-express",
        "description": "Student food court Asian express kitchen preparing sizzling woks, Hakka noodles, fried rice, and Indo-Chinese street appetizers.",
        "cuisine_type": "Indo-Chinese & Asian",
        "location": "Student Activity Center (SAC) Food Court, Stall 3",
        "category": "INSIDE_CAMPUS",
        "address": "SAC Building Food Court, Vidyashilp University, Bettenahalli – 562110",
        "latitude": Decimal("13.206500"),
        "longitude": Decimal("77.586200"),
        "distance_km": Decimal("0.08"),
        "price_range": "₹70 - ₹190",
        "dietary_categories": "VEG, NON_VEG",
        "pickup_instructions": "Pickup at SAC Food Court Counter 3.",
        "contact_phone": "+91 80 2345 6704",
        "contact_email": "dragonwok@vidyashilp.edu.in",
        "rating": Decimal("4.55"),
        "review_count": 24,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1541696432-82c6da8ce7bf?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1541696432-82c6da8ce7bf?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 12,
        "categories": [
            {
                "name": "Wok Noodles & Rice",
                "items": [
                    {"name": "Veg Hakka Noodles", "price": Decimal("95.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Wok-tossed noodles with shredded cabbage, carrots, bell peppers, and scallions in light soy."},
                    {"name": "Schezwan Chicken Fried Rice", "price": Decimal("140.00"), "dietary": "NON_VEG", "time": 12, "spice": "SPICY", "desc": "Fragrant long-grain rice wok-fried with tender chicken chunks, egg, and spicy Schezwan sauce."},
                    {"name": "Egg Fried Rice with Spring Onions", "price": Decimal("110.00"), "dietary": "NON_VEG", "time": 10, "spice": "MEDIUM", "desc": "Fluffy basmati rice tossed with scrambled farm eggs, soy, and white pepper."},
                    {"name": "Chilli Garlic Veg Noodles", "price": Decimal("105.00"), "dietary": "VEGAN", "time": 10, "spice": "SPICY", "desc": "Fiery noodles stir-fried with burnt garlic, red chillies, and farm veggies."},
                ]
            },
            {
                "name": "Starters & Gravies",
                "items": [
                    {"name": "Chilli Paneer Dry", "price": Decimal("130.00"), "dietary": "VEG", "time": 12, "spice": "SPICY", "desc": "Crispy fried cottage cheese cubes tossed with capsicum, onions, and green chillies."},
                    {"name": "Chicken Manchurian Gravy", "price": Decimal("150.00"), "dietary": "NON_VEG", "time": 14, "spice": "MEDIUM", "desc": "Juicy chicken meatballs simmered in savory garlic coriander soya gravy."},
                    {"name": "Crispy Veg Spring Rolls (4 Pcs)", "price": Decimal("85.00"), "dietary": "VEGAN", "time": 8, "spice": "MILD", "desc": "Golden fried rolls stuffed with seasoned shredded vegetables, served with sweet chilli dip."},
                    {"name": "Hot & Sour Veg Soup", "price": Decimal("65.00"), "dietary": "VEG", "time": 6, "spice": "MEDIUM", "desc": "Classic tangy broth with mushrooms, tofu, and bamboo shoots topped with crispy noodles."},
                ]
            }
        ]
    },

    # --- OUTSIDE CAMPUS (8 Verified Nearby Establishments) ---
    {
        "id": uuid.UUID("b1111111-1111-4111-c111-111111111111"),
        "name": "Veerashyva Thatte Idli Hotel",
        "slug": "veerashyva-thatte-idli",
        "description": "Famed local Karnataka breakfast spot on Chapparkallu Road known for giant spongy thatte idlis, benne dose, and aromatic filter coffee.",
        "cuisine_type": "Karnataka Tiffin & Breakfast",
        "location": "Chapparkallu Main Road, Bettenahalli Cross",
        "category": "OUTSIDE_CAMPUS",
        "address": "Chapparkallu Main Road, Bettenahalli, Bengaluru Rural, Karnataka – 562110",
        "latitude": Decimal("13.209500"),
        "longitude": Decimal("77.589800"),
        "distance_km": Decimal("1.20"),
        "price_range": "₹30 - ₹90",
        "dietary_categories": "VEG",
        "pickup_instructions": "Pickup counter facing Chapparkallu Road, Bettenahalli Cross.",
        "contact_phone": "+91 94812 34567",
        "contact_email": "veerashyva.idli@local.in",
        "rating": Decimal("4.75"),
        "review_count": 56,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 8,
        "categories": [
            {
                "name": "Traditional Thatte Idlis & Vadas",
                "items": [
                    {"name": "Bidadi Thatte Idli (Plate)", "price": Decimal("35.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Plump steamed rice idli served with spicy coconut chutney, potato sagu, and ghee."},
                    {"name": "Thatte Idli with Fresh White Butter (Benne)", "price": Decimal("50.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Signature thatte idli topped with generous dollop of country churned white butter."},
                    {"name": "Uddina Vada (Crispy Lentil Donut)", "price": Decimal("25.00"), "dietary": "VEG", "time": 3, "spice": "MILD", "desc": "Freshly fried hot medu vada with black pepper and ginger crunch."},
                    {"name": "Idli-Vada Combo Plate", "price": Decimal("55.00"), "dietary": "VEG", "time": 4, "spice": "MILD", "desc": "1 Big thatte idli + 1 crispy vada served with unlimited hot vegetable sambar."},
                ]
            },
            {
                "name": "Dosas & Rice Items",
                "items": [
                    {"name": "Benne Khali Dosa (2 Pcs)", "price": Decimal("60.00"), "dietary": "VEG", "time": 8, "spice": "MILD", "desc": "Soft spongy rice pancakes roasted in country butter, served with coconut chutney."},
                    {"name": "Open Masala Dosa", "price": Decimal("70.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Crispy roasted dosa spread with red chutney, dry coconut powder, and potato bhaji."},
                    {"name": "Chitranna (Lemon Rice with Peanuts)", "price": Decimal("40.00"), "dietary": "VEG", "time": 4, "spice": "MEDIUM", "desc": "Tempered turmeric rice tossed with mustard, curry leaves, and crunchy roasted peanuts."},
                    {"name": "Bisi Bele Bath with Boondi", "price": Decimal("55.00"), "dietary": "VEG", "time": 5, "spice": "MEDIUM", "desc": "Traditional Karnataka spiced lentil rice with vegetables, pure ghee, and kara boondi."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b2222222-2222-4222-c222-222222222222"),
        "name": "Shreeshaila Khanavali",
        "slug": "shreeshaila-khanavali",
        "description": "Authentic North Karnataka dining establishment celebrated for crisp hand-patted Jolada Rotti, Ennegayi, Shenga Chutney, and rustic village meals.",
        "cuisine_type": "North Karnataka Jolada Rotti",
        "location": "Rajanukunte Road, Near Kundana Gate",
        "category": "OUTSIDE_CAMPUS",
        "address": "Rajanukunte Road, Kundana Hobli, Bengaluru Rural – 562110",
        "latitude": Decimal("13.218500"),
        "longitude": Decimal("77.576200"),
        "distance_km": Decimal("2.60"),
        "price_range": "₹50 - ₹150",
        "dietary_categories": "VEG",
        "pickup_instructions": "Pickup at Shreeshaila Khanavali Parcel Counter, Main Entrance.",
        "contact_phone": "+91 94480 98765",
        "contact_email": "shreeshaila.khanavali@local.in",
        "rating": Decimal("4.60"),
        "review_count": 38,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1610192244261-3f33de3f55e4?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1610192244261-3f33de3f55e4?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 15,
        "categories": [
            {
                "name": "Jolada Rotti Oota (Meals)",
                "items": [
                    {"name": "Full Jolada Rotti Meal Oota", "price": Decimal("120.00"), "dietary": "VEG", "time": 10, "spice": "SPICY", "desc": "2 Crisp Jolada Rottis, Ennegayi (stuffed brinjal), Kaalu Palya, Jhunka, Shenga Chutney Pudi, Curd, Rice & Sambar."},
                    {"name": "Special Chapati Oota", "price": Decimal("110.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "3 Soft wheat chapatis with ghee, two regional curries, sprouted beans salad, rice, rasam, and buttermilk."},
                    {"name": "Jolada Rotti Single Plate (2 Rottis + Ennegayi)", "price": Decimal("65.00"), "dietary": "VEG", "time": 8, "spice": "SPICY", "desc": "2 Hot sorghum flatbreads served with traditional stuffed spicy brinjal curry."},
                    {"name": "Jhunka Vadi Portion with Shenga Pudi", "price": Decimal("45.00"), "dietary": "VEG", "time": 5, "spice": "MEDIUM", "desc": "Savory chickpea flour spiced squares served with roasted peanut powder and raw onions."},
                    {"name": "Country Churned Buttermilk", "price": Decimal("20.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Freshly churned sour buttermilk with crushed cumin and coriander."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b3333333-3333-4333-c333-333333333333"),
        "name": "Cart-o-Cafe",
        "slug": "cart-o-cafe",
        "description": "Trendy youth hangout in Rajanukunte serving loaded burgers, grilled wraps, crispy finger food, thickshakes, and cold beverages.",
        "cuisine_type": "Burgers, Fast Food & Shakes",
        "location": "Near Rajanukunte Junction, Doddaballapur Road",
        "category": "OUTSIDE_CAMPUS",
        "address": "Rajanukunte Town, Doddaballapura Highway, Bengaluru – 560064",
        "latitude": Decimal("13.193200"),
        "longitude": Decimal("77.568400"),
        "distance_km": Decimal("3.20"),
        "price_range": "₹60 - ₹200",
        "dietary_categories": "VEG, NON_VEG",
        "pickup_instructions": "Pickup at Cart-o-Cafe takeaway window on Station Road.",
        "contact_phone": "+91 80 2846 1122",
        "contact_email": "cartocafe@local.in",
        "rating": Decimal("4.50"),
        "review_count": 32,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 15,
        "categories": [
            {
                "name": "Gourmet Burgers & Sandwiches",
                "items": [
                    {"name": "Crunchy Chicken Supreme Burger", "price": Decimal("140.00"), "dietary": "NON_VEG", "time": 12, "spice": "MEDIUM", "desc": "Golden fried chicken fillet, double cheese slice, jalapenos, and spicy cocktail sauce in brioche bun."},
                    {"name": "Mushroom Swiss Veg Burger", "price": Decimal("125.00"), "dietary": "VEG", "time": 12, "spice": "MILD", "desc": "Pan-seared button mushrooms, melted Swiss cheese, caramelized onions in toasted sesame bun."},
                    {"name": "Chicken Tikka Grilled Sandwich", "price": Decimal("120.00"), "dietary": "NON_VEG", "time": 10, "spice": "MEDIUM", "desc": "Tandoori chicken shreds, green capsicum, and cheddar cheese pressed on jumbo bread."},
                    {"name": "Paneer Makhani Wrap", "price": Decimal("110.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Grilled cottage cheese in rich makhani gravy wrapped in flaky whole wheat paratha."},
                ]
            },
            {
                "name": "Fries & Monster Shakes",
                "items": [
                    {"name": "Cheesy Peri Peri Fries", "price": Decimal("85.00"), "dietary": "VEG", "time": 8, "spice": "SPICY", "desc": "Crispy potato fries loaded with warm cheese sauce and dusted with fiery peri peri seasoning."},
                    {"name": "Oreo Overload Thickshake", "price": Decimal("110.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Heavy blended vanilla ice cream with whole Oreo cookies and dark chocolate drizzle."},
                    {"name": "Belgian Chocolate Shake", "price": Decimal("120.00"), "dietary": "VEG", "time": 5, "spice": "MILD", "desc": "Rich dark cocoa thickshake topped with choco chips and whipped cream."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b4444444-4444-4444-c444-444444444444"),
        "name": "Rajanukunte Donne Biriyani Mane",
        "slug": "rajanukunte-donne-biriyani",
        "description": "Traditional Karnataka Military hotel style Donne Biriyani cooked in seeraga samba short-grain rice with aromatic green spice paste, served in dried leaf donnes.",
        "cuisine_type": "Donne Biriyani & Military Hotel",
        "location": "Rajanukunte Main Road",
        "category": "OUTSIDE_CAMPUS",
        "address": "Station Road, Rajanukunte, Bengaluru Rural – 560064",
        "latitude": Decimal("13.191500"),
        "longitude": Decimal("77.565800"),
        "distance_km": Decimal("3.50"),
        "price_range": "₹80 - ₹240",
        "dietary_categories": "NON_VEG, VEG",
        "pickup_instructions": "Collect from Parcel Counter, Ground Floor, Rajanukunte Station Road.",
        "contact_phone": "+91 98450 12345",
        "contact_email": "donnebiriyani@local.in",
        "rating": Decimal("4.70"),
        "review_count": 68,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 15,
        "categories": [
            {
                "name": "Authentic Donne Biriyani",
                "items": [
                    {"name": "Chicken Donne Biriyani", "price": Decimal("160.00"), "dietary": "NON_VEG", "time": 10, "spice": "SPICY", "desc": "Seeraga samba rice cooked with tender farm chicken, mint, coriander paste, and spices in eco-friendly donne."},
                    {"name": "Mutton Donne Biriyani (Special)", "price": Decimal("230.00"), "dietary": "NON_VEG", "time": 12, "spice": "SPICY", "desc": "Slow-cooked tender lamb chunks in fragrant jeera samba rice with onion raita and boiled egg."},
                    {"name": "Egg Donne Biriyani", "price": Decimal("120.00"), "dietary": "NON_VEG", "time": 8, "spice": "MEDIUM", "desc": "Aromatic donne rice served with two spiced fried eggs and rich gravy."},
                    {"name": "Veg Dum Donne Biriyani", "price": Decimal("100.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Flavored green herbs rice with fresh carrots, beans, peas, and golden fried paneer cubes."},
                ]
            },
            {
                "name": "Military Starters",
                "items": [
                    {"name": "Kshatriya Kebab (6 Pcs)", "price": Decimal("140.00"), "dietary": "NON_VEG", "time": 12, "spice": "SPICY", "desc": "Traditional crispy bone-in fried chicken pieces marinated in ginger-garlic and red chillies."},
                    {"name": "Chicken Pepper Dry", "price": Decimal("150.00"), "dietary": "NON_VEG", "time": 12, "spice": "SPICY", "desc": "Pan-roasted chicken tossed with freshly crushed Malabar black pepper and curry leaves."},
                    {"name": "Guntur Chicken Roast", "price": Decimal("155.00"), "dietary": "NON_VEG", "time": 12, "spice": "SPICY", "desc": "Fiery Andhra-style chicken roast with spicy red chilli paste."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b5555555-5555-4555-c555-555555555555"),
        "name": "Sri Raghavendra Hotel & Veg Uphaar",
        "slug": "sri-raghavendra-hotel",
        "description": "Reliable vegetarian highway restaurant on Doddaballapura Main Road serving south Indian dosas, idlis, and north Indian executive thalis.",
        "cuisine_type": "Pure Vegetarian & South Indian",
        "location": "Doddaballapura Main Highway",
        "category": "OUTSIDE_CAMPUS",
        "address": "Doddaballapur Main Road, Singanayakanahalli, Bengaluru – 560064",
        "latitude": Decimal("13.181200"),
        "longitude": Decimal("77.571500"),
        "distance_km": Decimal("4.30"),
        "price_range": "₹40 - ₹160",
        "dietary_categories": "VEG",
        "pickup_instructions": "Pickup at Raghavendra Hotel main cash & parcel counter.",
        "contact_phone": "+91 80 2856 7890",
        "contact_email": "raghavendra.hotel@local.in",
        "rating": Decimal("4.45"),
        "review_count": 45,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 12,
        "categories": [
            {
                "name": "Tiffins & Dosas",
                "items": [
                    {"name": "Mysore Masala Dosa", "price": Decimal("70.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Crispy golden crepe smeared with red garlic-chilli chutney and mashed potato filling."},
                    {"name": "Set Dosa (3 Pcs with Veg Sagu)", "price": Decimal("60.00"), "dietary": "VEG", "time": 8, "spice": "MILD", "desc": "Soft, fluffy sponge dosas served with creamy vegetable coconut sagu."},
                    {"name": "Rava Onion Dosa", "price": Decimal("75.00"), "dietary": "VEG", "time": 12, "spice": "MEDIUM", "desc": "Lacy, crisp semolina crepe sprinkled with finely chopped shallots and green chillies."},
                    {"name": "Poori Sagu (3 Pcs)", "price": Decimal("55.00"), "dietary": "VEG", "time": 6, "spice": "MILD", "desc": "Puffed whole-wheat pooris served with warm spiced potato-pea sagu."},
                ]
            },
            {
                "name": "North Indian Meals & Rotis",
                "items": [
                    {"name": "Executive North Indian Thali", "price": Decimal("140.00"), "dietary": "VEG", "time": 15, "spice": "MEDIUM", "desc": "2 Butter Naans, Paneer Butter Masala, Dal Makhani, Jeera Rice, Gulab Jamun, Salad."},
                    {"name": "Paneer Butter Masala with 2 Parathas", "price": Decimal("130.00"), "dietary": "VEG", "time": 12, "spice": "MILD", "desc": "Rich cashew tomato gravy with soft paneer cubes and whole-wheat lachha parathas."},
                    {"name": "Veg Fried Rice with Veg Manchurian Gravy Combo", "price": Decimal("130.00"), "dietary": "VEG", "time": 14, "spice": "MEDIUM", "desc": "Wok-tossed rice with savory vegetable balls in spicy garlic soy sauce."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b6666666-6666-4666-c666-666666666666"),
        "name": "Halli Sobagu Rural Kitchen",
        "slug": "halli-sobagu",
        "description": "Authentic Karnataka rural garden restaurant serving traditional Nati style chicken, mutton saaru, ragi mudde, and wood-fired delicacies.",
        "cuisine_type": "Nati Style & Karnataka Village",
        "location": "Kundana Gate, Chapparkallu Road",
        "category": "OUTSIDE_CAMPUS",
        "address": "Chapparkallu-Kundana Cross, Bengaluru Rural – 562110",
        "latitude": Decimal("13.226800"),
        "longitude": Decimal("77.594200"),
        "distance_km": Decimal("4.90"),
        "price_range": "₹90 - ₹260",
        "dietary_categories": "NON_VEG, VEG",
        "pickup_instructions": "Pickup at Halli Sobagu Outdoor Kitchen Counter, Kundana Cross.",
        "contact_phone": "+91 99001 23456",
        "contact_email": "hallisobagu@local.in",
        "rating": Decimal("4.55"),
        "review_count": 28,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 18,
        "categories": [
            {
                "name": "Ragi Mudde & Village Curries",
                "items": [
                    {"name": "Ragi Mudde with Nati Koli Saaru (Country Chicken)", "price": Decimal("190.00"), "dietary": "NON_VEG", "time": 15, "spice": "SPICY", "desc": "Two steamed finger millet balls served with fiery, rustic country chicken curry and rice."},
                    {"name": "Ragi Mudde with Bassaru (Veg Lentil)", "price": Decimal("110.00"), "dietary": "VEG", "time": 10, "spice": "MEDIUM", "desc": "Steamed ragi mudde with traditional strained green lentil curry and dill leaves palya."},
                    {"name": "Mutton Chops Dry Roast", "price": Decimal("220.00"), "dietary": "NON_VEG", "time": 16, "spice": "SPICY", "desc": "Tender lamb rib chops slow-roasted with shallots, garlic, and freshly grounded garam masala."},
                    {"name": "Ghee Rice with Chicken Gravy", "price": Decimal("160.00"), "dietary": "NON_VEG", "time": 12, "spice": "MEDIUM", "desc": "Fragrant seeraga samba ghee rice with homestyle spiced chicken curry and raita."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b7777777-7777-4777-c777-777777777777"),
        "name": "Subway Doddaballapura Highway",
        "slug": "subway-doddaballapura",
        "description": "Internationally recognized submarine sandwich restaurant preparing freshly baked 6-inch and footlong subs, salad bowls, and wraps with customizable sauces.",
        "cuisine_type": "Subs, Wraps & Salads",
        "location": "Highway Plaza, Doddaballapur Road",
        "category": "OUTSIDE_CAMPUS",
        "address": "Highway Plaza, Doddaballapur Main Road, Bengaluru – 560064",
        "latitude": Decimal("13.174000"),
        "longitude": Decimal("77.567000"),
        "distance_km": Decimal("5.40"),
        "price_range": "₹120 - ₹280",
        "dietary_categories": "VEG, NON_VEG",
        "pickup_instructions": "Pickup at Subway highway drive-thru / counter, Highway Plaza.",
        "contact_phone": "+91 80 2846 9900",
        "contact_email": "subway.doddaballapur@partner.in",
        "rating": Decimal("4.40"),
        "review_count": 35,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1509722747041-616f39b57569?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1509722747041-616f39b57569?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 10,
        "categories": [
            {
                "name": "Fresh Submarine Sandwiches (6-Inch)",
                "items": [
                    {"name": "Paneer Tikka Sub (6-inch)", "price": Decimal("175.00"), "dietary": "VEG", "time": 8, "spice": "MEDIUM", "desc": "Grilled tandoori paneer, crisp veggies, and southwest chipotle sauce on parmesan oregano bread."},
                    {"name": "Roasted Chicken Strip Sub (6-inch)", "price": Decimal("210.00"), "dietary": "NON_VEG", "time": 8, "spice": "MILD", "desc": "Tender roasted chicken strips with lettuce, tomatoes, and honey mustard dressing."},
                    {"name": "Veggie Delite Sub (6-inch)", "price": Decimal("135.00"), "dietary": "VEGAN", "time": 6, "spice": "MILD", "desc": "Crispy garden lettuce, cucumbers, bell peppers, olives, and sweet onion sauce."},
                    {"name": "Corn & Peas Spicy Sub (6-inch)", "price": Decimal("150.00"), "dietary": "VEG", "time": 8, "spice": "SPICY", "desc": "Juicy sweet corn and green peas patty seasoned with Indian spices and jalapeño cheese."},
                ]
            },
            {
                "name": "Sides & Cookies",
                "items": [
                    {"name": "Double Dark Chocolate Cookie", "price": Decimal("45.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Oven fresh soft baked cookie with rich Belgian dark chocolate chunks."},
                    {"name": "Crispy Hash Brown", "price": Decimal("40.00"), "dietary": "VEG", "time": 4, "spice": "MILD", "desc": "Golden fried shredded potato patty with savory herb seasoning."},
                ]
            }
        ]
    },
    {
        "id": uuid.UUID("b8888888-8888-4888-c888-888888888888"),
        "name": "Yablaka Treats & Bakes",
        "slug": "yablaka-treats-bakes",
        "description": "Neighborhood bakery and confectionery offering fresh cream pastries, savory hot puffs, artisan celebration cakes, and iced cold coffees.",
        "cuisine_type": "Bakery, Pastries & Desserts",
        "location": "Rajanukunte Railway Cross",
        "category": "OUTSIDE_CAMPUS",
        "address": "Railway Station Road, Rajanukunte, Bengaluru – 560064",
        "latitude": Decimal("13.189500"),
        "longitude": Decimal("77.564000"),
        "distance_km": Decimal("3.70"),
        "price_range": "₹30 - ₹120",
        "dietary_categories": "VEG",
        "pickup_instructions": "Pickup at Yablaka Bakes Counter, Railway Cross Road.",
        "contact_phone": "+91 80 2846 4433",
        "contact_email": "yablaka.bakes@local.in",
        "rating": Decimal("4.50"),
        "review_count": 22,
        "is_active": True,
        "is_approved": True,
        "logo_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=160&q=80",
        "banner_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1000&q=80",
        "estimated_prep_time_minutes": 5,
        "categories": [
            {
                "name": "Pastries & Cakes",
                "items": [
                    {"name": "Dutch Truffle Chocolate Pastry", "price": Decimal("75.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Rich layered chocolate sponge filled with glossy dark chocolate ganache."},
                    {"name": "Red Velvet Pastry Slice", "price": Decimal("85.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Velvety cocoa sponge layered with vanilla cream cheese frosting."},
                    {"name": "Fresh Pineapple Gateau Slice", "price": Decimal("65.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Light sponge filled with whipped cream and diced fresh Queen pineapple."},
                ]
            },
            {
                "name": "Savory Hot Puffs & Shakes",
                "items": [
                    {"name": "Spicy Veg Puff", "price": Decimal("30.00"), "dietary": "VEG", "time": 2, "spice": "MEDIUM", "desc": "Flaky golden puff pastry stuffed with spiced potato, peas, and onion masala."},
                    {"name": "Paneer Tikka Puff", "price": Decimal("45.00"), "dietary": "VEG", "time": 2, "spice": "MEDIUM", "desc": "Crisp puff stuffed with cottage cheese cubes in smoky tandoori marinade."},
                    {"name": "Chilled Cold Coffee Bottle", "price": Decimal("60.00"), "dietary": "VEG", "time": 2, "spice": "MILD", "desc": "Creamy sweet cold coffee in grab-and-go bottle."},
                ]
            }
        ]
    }
]


def seed_food_database_if_empty(db: Session) -> None:
    """Idempotently seeds or synchronizes Vidyashilp University campus and surrounding restaurants, menus, and demo orders."""

    for r_data in RESTAURANTS_DATA:
        # Check if restaurant exists by slug or ID
        existing_r = (
            db.query(Restaurant)
            .filter((Restaurant.slug == r_data["slug"]) | (Restaurant.restaurant_id == r_data["id"]))
            .first()
        )

        if not existing_r:
            existing_r = Restaurant(
                restaurant_id=r_data["id"],
                name=r_data["name"],
                slug=r_data["slug"],
                description=r_data["description"],
                cuisine_type=r_data["cuisine_type"],
                location=r_data["location"],
                category=r_data["category"],
                address=r_data["address"],
                latitude=r_data["latitude"],
                longitude=r_data["longitude"],
                distance_km=r_data["distance_km"],
                price_range=r_data["price_range"],
                dietary_categories=r_data["dietary_categories"],
                pickup_instructions=r_data["pickup_instructions"],
                contact_phone=r_data["contact_phone"],
                contact_email=r_data["contact_email"],
                rating=r_data["rating"],
                review_count=r_data["review_count"],
                is_active=r_data["is_active"],
                is_approved=r_data["is_approved"],
                logo_url=r_data["logo_url"],
                banner_url=r_data["banner_url"],
                estimated_prep_time_minutes=r_data["estimated_prep_time_minutes"],
            )
            db.add(existing_r)
            db.flush()
        else:
            # Update fields to match verified Vidyashilp attributes
            existing_r.name = r_data["name"]
            existing_r.slug = r_data["slug"]
            existing_r.description = r_data["description"]
            existing_r.cuisine_type = r_data["cuisine_type"]
            existing_r.location = r_data["location"]
            existing_r.category = r_data["category"]
            existing_r.address = r_data["address"]
            existing_r.latitude = r_data["latitude"]
            existing_r.longitude = r_data["longitude"]
            existing_r.distance_km = r_data["distance_km"]
            existing_r.price_range = r_data["price_range"]
            existing_r.dietary_categories = r_data["dietary_categories"]
            existing_r.pickup_instructions = r_data["pickup_instructions"]
            existing_r.rating = r_data["rating"]
            existing_r.review_count = r_data["review_count"]
            existing_r.banner_url = r_data["banner_url"]
            existing_r.is_active = True
            existing_r.is_approved = True
            db.flush()

        # Seed 7-day operating hours
        for day in range(7):
            hour = (
                db.query(RestaurantOperatingHour)
                .filter(
                    RestaurantOperatingHour.restaurant_id == existing_r.restaurant_id,
                    RestaurantOperatingHour.day_of_week == day,
                )
                .first()
            )
            if not hour:
                hour = RestaurantOperatingHour(
                    id=uuid.uuid4(),
                    restaurant_id=existing_r.restaurant_id,
                    day_of_week=day,
                    open_time=time(7, 30 if existing_r.category == "INSIDE_CAMPUS" else 8, 0),
                    close_time=time(22, 0),
                    is_closed=False,
                )
                db.add(hour)

        # Seed categories & menu items
        for order_idx, cat_data in enumerate(r_data.get("categories", []), start=1):
            category = (
                db.query(MenuCategory)
                .filter(
                    MenuCategory.restaurant_id == existing_r.restaurant_id,
                    MenuCategory.name == cat_data["name"],
                )
                .first()
            )
            if not category:
                category = MenuCategory(
                    category_id=uuid.uuid4(),
                    restaurant_id=existing_r.restaurant_id,
                    name=cat_data["name"],
                    description=f"{cat_data['name']} selection at {existing_r.name}",
                    display_order=order_idx,
                    is_active=True,
                )
                db.add(category)
                db.flush()

            for item_data in cat_data.get("items", []):
                menu_item = (
                    db.query(MenuItem)
                    .filter(
                        MenuItem.restaurant_id == existing_r.restaurant_id,
                        MenuItem.name == item_data["name"],
                    )
                    .first()
                )
                if not menu_item:
                    menu_item = MenuItem(
                        item_id=uuid.uuid4(),
                        restaurant_id=existing_r.restaurant_id,
                        category_id=category.category_id,
                        name=item_data["name"],
                        description=item_data["desc"],
                        price=item_data["price"],
                        dietary_type=item_data["dietary"],
                        is_available=True,
                        inventory_count=50,
                        preparation_time_minutes=item_data["time"],
                        spice_level=item_data["spice"],
                    )
                    db.add(menu_item)
                else:
                    menu_item.price = item_data["price"]
                    menu_item.dietary_type = item_data["dietary"]
                    menu_item.is_available = True
                    menu_item.preparation_time_minutes = item_data["time"]

    # Assign Vendor Memberships for Chef Rajesh Sharma (Inside Campus Stalls)
    canteen_r = db.query(Restaurant).filter(Restaurant.slug == "vidyashilp-central-canteen").first()
    if canteen_r:
        vm1 = (
            db.query(VendorMembership)
            .filter(
                VendorMembership.user_id == TEST_VENDOR_CHEF_ID,
                VendorMembership.restaurant_id == canteen_r.restaurant_id,
            )
            .first()
        )
        if not vm1:
            db.add(
                VendorMembership(
                    membership_id=uuid.uuid4(),
                    user_id=TEST_VENDOR_CHEF_ID,
                    restaurant_id=canteen_r.restaurant_id,
                    role="OWNER",
                    is_active=True,
                )
            )

    shilp_r = db.query(Restaurant).filter(Restaurant.slug == "shilp-cafe-bakery").first()
    if shilp_r:
        vm2 = (
            db.query(VendorMembership)
            .filter(
                VendorMembership.user_id == TEST_VENDOR_CHEF_ID,
                VendorMembership.restaurant_id == shilp_r.restaurant_id,
            )
            .first()
        )
        if not vm2:
            db.add(
                VendorMembership(
                    membership_id=uuid.uuid4(),
                    user_id=TEST_VENDOR_CHEF_ID,
                    restaurant_id=shilp_r.restaurant_id,
                    role="MANAGER",
                    is_active=True,
                )
            )

    # Seed Transit Bus Stop Associations for multimodal campus journey planning
    test_stop_id = uuid.UUID("99999999-9999-4999-b999-999999999999")
    if canteen_r:
        assoc = db.query(RestaurantBusStopAssociation).filter(
            RestaurantBusStopAssociation.restaurant_id == canteen_r.restaurant_id,
            RestaurantBusStopAssociation.stop_id == test_stop_id,
        ).first()
        if not assoc:
            db.add(
                RestaurantBusStopAssociation(
                    id=uuid.uuid4(),
                    restaurant_id=canteen_r.restaurant_id,
                    stop_id=test_stop_id,
                    stop_name="Vidyashilp Campus Main Gate Shuttle Stop",
                    stop_code="VU-GATE-01",
                    walking_time_minutes=3,
                    distance_meters=180,
                    is_primary=True,
                )
            )

    # Seed Live Demonstration Orders for Alex Chen (1 in PREPARING with 6-digit pickup code, 1 COMPLETED with review)
    if canteen_r:
        thali_item = db.query(MenuItem).filter(MenuItem.restaurant_id == canteen_r.restaurant_id, MenuItem.name.ilike("%Thali%")).first()
        coffee_item = db.query(MenuItem).filter(MenuItem.restaurant_id == canteen_r.restaurant_id, MenuItem.name.ilike("%Coffee%")).first()

        existing_order = db.query(FoodOrder).filter(FoodOrder.user_id == TEST_STUDENT_ALEX_ID).first()
        if not existing_order and thali_item and coffee_item:
            order_id = uuid.uuid4()
            pickup_code = "742918"
            p_hash = hash_pickup_code(pickup_code, str(order_id))

            demo_order = FoodOrder(
                order_id=order_id,
                order_number="VU-20261124-7429",
                user_id=TEST_STUDENT_ALEX_ID,
                restaurant_id=canteen_r.restaurant_id,
                status="PREPARING",
                subtotal_amount=Decimal("135.00"),
                tax_amount=Decimal("6.75"),
                fee_amount=Decimal("5.00"),
                total_amount=Decimal("146.75"),
                payment_method="PAY_ON_PICKUP",
                payment_status="PENDING",
                pickup_code=pickup_code,
                pickup_verification_hash=p_hash,
                special_instructions="Less spicy please. Will collect after Lecture Hall 204.",
                idempotency_key="demo-alex-order-prep-001",
                created_at=datetime.now(timezone.utc) - timedelta(minutes=15),
            )
            db.add(demo_order)
            db.flush()

            # Add order items
            item1 = FoodOrderItem(
                order_item_id=uuid.uuid4(),
                order_id=order_id,
                item_id=thali_item.item_id,
                item_name_snapshot=thali_item.name,
                unit_price_snapshot=thali_item.price,
                quantity=1,
                total_price_snapshot=thali_item.price,
            )
            item2 = FoodOrderItem(
                order_item_id=uuid.uuid4(),
                order_id=order_id,
                item_id=coffee_item.item_id,
                item_name_snapshot=coffee_item.name,
                unit_price_snapshot=coffee_item.price,
                quantity=1,
                total_price_snapshot=coffee_item.price,
            )
            db.add_all([item1, item2])

            # Status history
            h1 = OrderStatusHistory(
                history_id=uuid.uuid4(),
                order_id=order_id,
                from_status="NONE",
                to_status="PLACED",
                changed_by_user_id=TEST_STUDENT_ALEX_ID,
                created_at=datetime.now(timezone.utc) - timedelta(minutes=15),
            )
            h2 = OrderStatusHistory(
                history_id=uuid.uuid4(),
                order_id=order_id,
                from_status="PLACED",
                to_status="ACCEPTED",
                changed_by_user_id=TEST_VENDOR_CHEF_ID,
                created_at=datetime.now(timezone.utc) - timedelta(minutes=12),
            )
            h3 = OrderStatusHistory(
                history_id=uuid.uuid4(),
                order_id=order_id,
                from_status="ACCEPTED",
                to_status="PREPARING",
                changed_by_user_id=TEST_VENDOR_CHEF_ID,
                created_at=datetime.now(timezone.utc) - timedelta(minutes=8),
            )
            db.add_all([h1, h2, h3])

            # Also create a completed order with a verified review
            comp_id = uuid.uuid4()
            comp_order = FoodOrder(
                order_id=comp_id,
                order_number="VU-20261123-1102",
                user_id=TEST_STUDENT_ALEX_ID,
                restaurant_id=canteen_r.restaurant_id,
                status="COMPLETED",
                subtotal_amount=Decimal("110.00"),
                tax_amount=Decimal("5.50"),
                fee_amount=Decimal("5.00"),
                total_amount=Decimal("120.50"),
                payment_method="PAY_ON_PICKUP",
                payment_status="PAID_ON_PICKUP",
                pickup_code="123456",
                pickup_verification_hash=hash_pickup_code("123456", str(comp_id)),
                pickup_verified_at=datetime.now(timezone.utc) - timedelta(days=1),
                idempotency_key="demo-alex-order-comp-002",
                created_at=datetime.now(timezone.utc) - timedelta(days=1),
            )
            db.add(comp_order)
            db.flush()

            # Add order item for completed demo order
            db.add(
                FoodOrderItem(
                    order_item_id=uuid.uuid4(),
                    order_id=comp_id,
                    item_id=thali_item.item_id if thali_item else None,
                    item_name_snapshot="Vidyashilp Special South Indian Lunch Thali",
                    unit_price_snapshot=Decimal("110.00"),
                    quantity=1,
                    total_price_snapshot=Decimal("110.00"),
                    special_instructions="Counter pickup completed",
                )
            )

            rev = RestaurantReview(
                review_id=uuid.uuid4(),
                restaurant_id=canteen_r.restaurant_id,
                order_id=comp_id,
                user_id=TEST_STUDENT_ALEX_ID,
                rating=5,
                comment="The Vidyashilp Special Veg Thali is unbeatable value for money! Hot, fresh and quick counter pickup between classes.",
                created_at=datetime.now(timezone.utc) - timedelta(days=1),
            )
            db.add(rev)

    db.commit()
