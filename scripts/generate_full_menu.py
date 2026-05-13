# -*- coding: utf-8 -*-
"""Build data/menu.js from Cuore All Day Menu PDF text (prices not in PDF — placeholders)."""
import json
import hashlib

# Curated Unsplash photo IDs (verified on images.unsplash.com). Rotated per dish — food-related, not random Picsum.
UNSPLASH_MASTER = (
    "1547592166-23ac45744acd",
    "1512621776951-a57141f2eefd",
    "1565299624946-b28f40a0ae38",
    "1585937421612-70a008356fbe",
    "1504674900247-0877df9cc836",
    "1540189549336-e6e99c3679fe",
    "1546069901-ba9599a7e63c",
    "1504754524776-8f4f37790ca0",
    "1517248135467-4c7edcad34c4",
)


def _unsplash_url(photo_slug: str) -> str:
    return f"https://images.unsplash.com/photo-{photo_slug}?w=900&h=700&fit=crop&auto=format&q=82"


def _mixkit_mp4(video_id: int) -> str:
    return f"https://assets.mixkit.co/videos/{video_id}/{video_id}-720.mp4"


# Thematic Mixkit clips (food / prep / drinks) — replace with your own kitchen footage when ready.
_MIXKIT_BY_CAT = {
    "soups": 36545,  # chef carefully preparing a dish
    "indian-small-plates": 43059,  # cook preparing something in a pan
    "global-tapas": 43925,  # bowl with yogurt and fruit
    "salads-chaats": 40531,  # healthy salad with avocado
    "between-bread": 43903,  # slicing bread
    "fries-dosa": 40524,  # top view slicing vegetables (kitchen prep)
    "pizza": 43012,  # kitchen prep (veg-friendly; avoid pepperoni hero clip)
    "dimsum-sushi": 43012,  # close shot cook preparing a dish
    "pasta-risotto": 12171,  # parmesan on spaghetti
    "asian": 43059,  # pan / wok-style prep
    "indian-mains-north": 36545,
    "indian-mains-west": 43900,  # chopping avocado / fresh prep
    "accompaniments": 10420,  # fresh vegetables on wooden board
    "southern": 40522,  # washing lettuce
    "downtown": 43059,
    "desserts": 50051,  # birthday cake / celebration cake
    "gelato": 18329,  # Neapolitan ice cream detail
    "beverages": 4989,  # coffee preparation sequence
}

_PREFIX_TO_CAT = (
    ("soup-", "soups"),
    ("isp-", "indian-small-plates"),
    ("gt-", "global-tapas"),
    ("sc-", "salads-chaats"),
    ("bb-", "between-bread"),
    ("fd-", "fries-dosa"),
    ("pz-", "pizza"),
    ("ds-", "dimsum-sushi"),
    ("pr-", "pasta-risotto"),
    ("as-", "asian"),
    ("in-", "indian-mains-north"),
    ("iw-", "indian-mains-west"),
    ("ac-", "accompaniments"),
    ("so-", "southern"),
    ("dt-", "downtown"),
    ("de-", "desserts"),
    ("ge-", "gelato"),
    ("be-", "beverages"),
)


def infer_category(item_id: str) -> str:
    for prefix, cid in _PREFIX_TO_CAT:
        if item_id.startswith(prefix):
            return cid
    return "global-tapas"


def themed_images(cat_id: str, item_id: str):
    """Four stable food stills per dish — curated Unsplash pool, rotated by menu section."""
    h = int(hashlib.md5(item_id.encode()).hexdigest(), 16)
    order = list(_MIXKIT_BY_CAT.keys())
    try:
        rot = order.index(cat_id)
    except ValueError:
        rot = 0
    m = list(UNSPLASH_MASTER)
    n = len(m)
    pool = m[rot % n :] + m[: rot % n]
    start = (h + rot * 7) % n
    step = 2
    return [_unsplash_url(pool[(start + i * step) % n]) for i in range(4)]


def themed_video(cat_id: str, item_id: str) -> str:
    """Short stock clip matched to course type; swap for your plated dish videos."""
    if item_id.startswith("pz-"):
        return _mixkit_mp4(43012)  # prep / pass — swap for your wood-fired pizza reel
    if item_id.startswith("ge-"):
        return _mixkit_mp4(10371)  # ice cream composition
    if item_id.startswith("de-"):
        return _mixkit_mp4(50051)
    if item_id.startswith("be-"):
        if "cold-brew" in item_id or "chai" in item_id:
            return _mixkit_mp4(4989)
        if "chaas" in item_id or "lime" in item_id or "water" in item_id or "aerated" in item_id:
            return _mixkit_mp4(43925)
    return _mixkit_mp4(_MIXKIT_BY_CAT.get(cat_id, 36545))


def media_for(item_id: str):
    cat_id = infer_category(item_id)
    return themed_images(cat_id, item_id), themed_video(cat_id, item_id)


def item(
    item_id,
    name_en,
    name_gu,
    portion_en,
    portion_gu,
    desc_en,
    desc_gu,
    price,
    spice="mild",
    tags=None,
):
    tags = tags or []
    if not desc_gu:
        desc_gu = desc_en
    imgs, vid = media_for(item_id)
    return {
        "id": item_id,
        "nameEn": name_en,
        "nameGu": name_gu or name_en,
        "portionEn": portion_en,
        "portionGu": portion_gu or portion_en,
        "descEn": desc_en,
        "descGu": desc_gu,
        "price": price,
        "spice": spice,
        "tags": tags,
        "images": imgs,
        "videoUrl": vid,
    }


def cat(cid, name_en, name_gu, items):
    return {"id": cid, "nameEn": name_en, "nameGu": name_gu, "items": items}


CATEGORIES = [
    cat(
        "soups",
        "Soups & Shorbas",
        "સૂપ અને શોરબા",
        [
            item(
                "soup-tomato-orange-rasam",
                "Tomato Orange Rasam",
                "ટામેટા નારંગી રસમ",
                "Bowl ~280 ml",
                "કૂડો ~૨૮૦ મિ.લી.",
                "South Indian rasam of ripe tomatoes and fresh orange; orange foam, black olive dust, curry leaves, spiced podi papad roll.",
                "",
                265,
                "medium",
                ["vegan"],
            ),
            item(
                "soup-badami-mushroom",
                "Badami Mushroom Velouté",
                "બદામી મશરૂમ વેલઉટે",
                "Bowl ~280 ml",
                "કૂડો ~૨૮૦ મિ.લી.",
                "Mughlai-style almond and mushroom velouté with saffron and truffle oil; saffron foam, herb oil, mini truffle naan.",
                "",
                325,
                "mild",
                ["dairy", "nuts"],
            ),
            item(
                "soup-pumpkin-coconut",
                "Roasted Pumpkin & Coconut Velouté",
                "ભટ્ટા નારિયેળ વેલઉટે",
                "Bowl ~280 ml",
                "કૂડો ~૨૮૦ મિ.લી.",
                "Slow-roasted pumpkin and garlic, coconut milk and lemongrass; coconut cream, basil oil, chilli oil, pesto sourdough with olive–jalapeño tapenade.",
                "",
                295,
                "mild",
                ["vegan"],
            ),
            item(
                "soup-lemon-cilantro-tofu",
                "Lemon Cilantro Tofu Noodle Soup",
                "લીંબુ કોથમીર ટોફૂ નૂડલ સૂપ",
                "Bowl ~320 ml",
                "કૂડો ~૩૨૦ મિ.લી.",
                "Light citrus broth with tofu, vegetables and noodles; coriander and lemon — clean and gently spiced.",
                "",
                275,
                "mild",
                ["vegan"],
            ),
            item(
                "soup-szechuan-fire",
                "Szechuan Fire Broth",
                "સેઝવાન ફાયર બ્રોથ",
                "Bowl ~280 ml",
                "કૂડો ~૨૮૦ મિ.લી.",
                "Indo-Chinese hot & sour vegetable soup with garlic, chilli and soy — spicy, tangy, comforting.",
                "",
                255,
                "spicy",
                ["vegan"],
            ),
            item(
                "soup-veg-manchow",
                "Vegetable Manchow Soup",
                "વેજિટેબલ મંચાઉ સૂપ",
                "Bowl ~280 ml",
                "કૂડો ~૨૮૦ મિ.લી.",
                "Classic Indo-Chinese soup with vegetables, garlic, soy and chilli; finished with crispy noodles.",
                "",
                255,
                "medium",
                ["vegan"],
            ),
        ],
    ),
    cat(
        "indian-small-plates",
        "Indian Small Plates & Regional Inspirations",
        "ભારતીય નાના પ્લેટ્સ",
        [
            item("isp-dahi-burrata-kebab", "Dahi Burrata Kebab", "દહીં બુરાતા કબાબ", "4 pcs", "૪ નગ", "Hung curd and burrata in crisp corn crust; blueberry chutney, coriander pesto.", "", 445, "medium", ["dairy"]),
            item("isp-paneer-angara", "Paneer Angara Tikka", "પનીર અંગારા ટિક્કા", "6 pcs", "૬ નગ", "Char-grilled paneer, smoky yogurt marinade, kasuri methi; roasted pepper chutney.", "", 395, "medium", ["dairy"]),
            item("isp-gongura-paneer", "Gongura Paneer Tikka", "ગોંગુરા પનીર ટિક્કા", "6 pcs", "૬ નગ", "Tangy gongura marinade, Andhra-style; yellow chilli chutney.", "", 415, "medium", ["dairy"]),
            item("isp-malai-paneer", "Malai Paneer Tikka", "મલાઈ પનીર ટિક્કા", "6 pcs", "૬ નગ", "Rich malai and mild spices, char-grilled smoky finish.", "", 385, "mild", ["dairy"]),
            item("isp-mirchi-paneer-rolls", "Rajasthani Mirchi Paneer Rolls", "મિર્ચી પનીર રોલ્સ", "5 pcs", "૫ નગ", "Stuffed chillies, besan batter, flash-fried; yellow chilli yogurt, carrot koshimbir.", "", 365, "spicy", ["dairy"]),
            item("isp-malai-broccoli", "Malai Broccoli Polonaise", "મલાઈ બ્રોકોલી", "Portion", "પોર્શન", "Malai-marinated broccoli, spiced cream, garlic–almond polonaise; coriander pesto.", "", 375, "mild", ["dairy", "nuts"]),
            item("isp-rajma-galouti", "Smoky Rajma Galouti on baby Warqi Paratha", "રાજમા ગલાઉટી", "3 pcs + paratha", "૩ + પરાઠા", "Awadhi rajma galouti on saffron warqi paratha; cream cheese–feta, silver leaf, mint pesto.", "", 425, "medium", ["dairy"]),
            item("isp-corn-paneer-seekh", "Corn & Paneer Gilafi Seekh", "મકાઈ પનીર સીખ", "6 pcs", "૬ નગ", "Seekh of corn, paneer and vegetables, bell pepper crust; tandoori salad.", "", 395, "medium", ["dairy"]),
            item("isp-dilli-achari-chaap", "Dilli 6 Achari Soya Chaap", "દિલ્લી અચારી ચાપ", "Portion", "પોર્શન", "Tandoor soya chaap, Punjabi achari spices, chilli butter, panch phoran dust.", "", 345, "spicy", ["vegan"]),
            item("isp-kathal-shami", "Kathal Shami Kebab", "કઠાળ શામી કબાબ", "4 pcs", "૪ નગ", "Rampur–Moradabad style jackfruit shami, pan-seared; coriander pesto.", "", 365, "medium", ["vegan"]),
            item("isp-kokum-aloo", "Tandoori Curry Leaf Kokum Aloo", "કોકમ આલુ", "Portion", "પોર્શન", "Charred baby potatoes, mustard oil, curry leaves, kokum reduction, papadum shards.", "", 295, "medium", ["vegan"]),
            item("isp-ghee-podi-idli", "Ghee Podi Idli, Reimagined", "ઘી પોડી ઇડલી", "6 mini idlis", "૬ મિની", "Cocktail idlis in desi ghee, mustard, curry leaves, house podi; coconut and tomato chutneys.", "", 285, "medium", ["dairy"]),
            item("isp-tandoori-sizzler", "Tandoori Veg Kebab Sizzler Platter", "તંદૂરી સિઝલર પ્લેટર", "Sharing", "શેરિંગ", "Paneer tikka, rajma galouti, achari chaap, gilafi seekh — sizzling with chutneys.", "", 695, "medium", ["dairy"]),
        ],
    ),
    cat(
        "global-tapas",
        "Global Tapas & Fusion Appetizers",
        "ગ્લોબલ ટપાસ",
        [
            item("gt-mushroom-arancini", "Mushroom Truffle Arancini", "મશરૂમ ટ્રફલ અરાન્ચિની", "6 pcs", "૬ નગ", "Risotto balls, wild mushrooms, burnt garlic, truffle oil, mozzarella; arrabbiata cream.", "", 395, "mild", ["dairy"]),
            item("gt-four-cheese-crostini", "Cuore Four Cheese Crostini", "ચાર ચીઝ ક્રોસ્ટીની", "4 pcs", "૪ નગ", "Grilled sourdough, ricotta, cheddar, mozzarella, feta, chili honey.", "", 345, "mild", ["dairy"]),
            item("gt-thepla-quesadilla", "Thepla Quesadilla", "થેપલા કેસાડિલા", "Quartered + dips", "કાપેલું + ડિપ", "Thepla, refried beans, jalapeños, chipotle mayo, smoky tomato.", "", 425, "medium", ["dairy"]),
            item("gt-polenta-ratatouille", "Herbed Polenta Bites with Ratatouille & Creamy Pesto", "પોલેન્ટા રતાતુઇલ", "Portion", "પોર્શન", "Polenta cakes, pesto, Provençal ratatouille, basil oil, parmesan.", "", 385, "mild", ["dairy"]),
            item("gt-enchiladas", "Corn, Spinach & Edamame Enchiladas with Green Chilli Queso", "એન્ચિલાડા", "2 rolls", "૨ રોલ", "Soft tortillas, green chilli queso — fresh and balanced.", "", 415, "medium", ["dairy"]),
            item("gt-moroccan-paneer", "Moroccan Cottage Cheese Skewers", "મોરોક્કન પનીર", "4 skewers", "૪ સ્ક્યૂર", "Harissa paneer, peppers, onion; mint yogurt, hummus, pomegranate spice.", "", 395, "medium", ["dairy"]),
            item("gt-falafel-sliders", "Falafel Sliders with Tahini Cream", "ફલાફેલ સ્લાઇડર", "3 sliders", "૩ સ્લાઇડર", "Mini pita, falafel, tahini, basil pesto, Lebanese pickles.", "", 365, "mild", ["vegan"]),
            item("gt-mezze", "Middle Eastern Mezze", "મિઝે પ્લેટર", "Sharing", "શેરિંગ", "Hummus, muhammara, baba ghanoush, falafel, za’atar pita crisps.", "", 445, "mild", ["vegan"]),
            item("gt-malaysian-satay", "Malaysian Tofu, Broccoli, Baby Corn Satay", "સતે સ્ક્યૂર", "4 skewers", "૪ સ્ક્યૂર", "Satay glaze, chilli–pineapple peanut dip, acar salad.", "", 375, "medium", ["vegan"]),
        ],
    ),
    cat(
        "salads-chaats",
        "Salads, Chaats & Garden Plates",
        "સલાડ અને ચાટ",
        [
            item("sc-watermelon", "Watermelon Carpaccio al Fresco", "વોટરમેલન કાર્પાચિઓ", "Portion", "પોર્શન", "Watermelon, pomegranate molasses, balsamic, lime, feta, pine nuts, mint oil.", "", 345, "mild", ["dairy", "nuts"]),
            item("sc-chaat-trilogy", "The Chaat Trilogy", "ચાટ ટ્રાયલોજી", "9 bites", "૯ બાઇટ્સ", "Mini raj kachori, palak patta chaat, dahi vada fusion — three moods.", "", 365, "medium", ["dairy"]),
            item("sc-bombay-bali-bhel", "Bombay Meets Bali Bhel", "બોમ્બે બાલી ભેળ", "Portion", "પોર્શન", "Bhel with avocado, puffed rice, peanuts, tamarind–mint, Juhu Chowpatty masala.", "", 295, "mild", ["vegan"]),
            item("sc-pomme-pave", "Pomme Pavé Chaat", "પોમ પાવે ચાટ", "Portion", "પોર્શન", "French potato pavé, spiced yogurt, tamarind, mint, refined chaat textures.", "", 325, "mild", ["dairy"]),
            item("sc-cuore-mexicana", "Cuore Mexicana", "ક્યોરે મેક્સિકાના", "Sharing", "શેરિંગ", "Papdi chaat meets Mexican street — beans, guacamole, corn, jalapeños, pico de gallo.", "", 365, "medium", ["vegan"]),
            item("sc-aegean-bowl", "The Aegean Bowl", "એજિયન બાઉલ", "Bowl", "બાઉલ", "Mediterranean quinoa, olives, peppers, ricotta, tzatziki, cranberry and blueberry.", "", 385, "mild", ["dairy"]),
            item("sc-cheese-croquettes", "Cheese Fondue Croquettes", "ચીઝ ક્રોકેટ", "5 pcs", "૫ નગ", "Potato and corn croquettes, molten cheese; chilli jam, chipotle dip.", "", 335, "mild", ["dairy"]),
            item("sc-spanakopita", "Spanakopita Cigars", "સ્પેનાકોપિતા", "5 pcs", "૫ નગ", "Phyllo, spinach, feta, olives; harissa honey dip.", "", 325, "mild", ["dairy"]),
            item("sc-gochujang-lotus", "Korean Gochujang Lotus Stems", "ગોચુજાંગ કમળ કંદ", "Portion", "પોર્શન", "Lotus stem, gochujang glaze, garlic, sesame — umami crunch.", "", 315, "medium", ["vegan"]),
        ],
    ),
    cat(
        "between-bread",
        "Between Bread & Indulgence",
        "સેન્ડવિચ અને બર્ગર",
        [
            item("bb-bombay-nostalgia", "The Bombay Nostalgia", "બોમ્બે નોસ્ટાલ્જિયા", "1 sandwich", "૧ સેન્ડવિચ", "Mint chutney, peanut–garlic chutney, curry leaf potato, beetroot, tomato, cheese — pressed.", "", 325, "medium", ["dairy"]),
            item("bb-paneer-siciliana", "Paneer Siciliana Panino", "પનીર સિસિલિયાના", "1 panini", "૧ પાનીની", "Smoky red pepper–tomato pesto, paneer, zucchini, mozzarella.", "", 385, "mild", ["dairy"]),
            item("bb-mediterranean-melt", "Mediterranean Melt", "મેડિટરેનિયન મેલ્ટ", "1 panini", "૧ પાનીની", "Falafel crumble, olives, hummus, harissa aioli.", "", 375, "mild", ["vegan"]),
            item("bb-new-york-melt", "The New York Melt", "ન્યૂ યોર્ક મેલ્ટ", "1 brioche", "૧ બ્રિયોશ", "Jackfruit kebab patty, cheddar, lettuce, tomato, pickled onions, coriander chilli pesto mayo.", "", 395, "medium", ["dairy"]),
            item("bb-maharaja-royale", "The Maharaja Veg Royale", "મહારાજા વેજ રોયલ", "1 brioche", "૧ બ્રિયોશ", "Paneer–palak patty, molten cheese core, smoked tomato chutney, mint aioli.", "", 415, "medium", ["dairy"]),
            item("bb-burrata-soleil", "Burrata Soleil", "બુરાતા સોલેઇલ", "Portion", "પોર્શન", "Burrata, slow-roasted cherry tomatoes, pesto, basil oil, pistachio dust, sourdough.", "", 445, "mild", ["dairy", "nuts"]),
            item("bb-sundal-salad", "Southern Sundal Salad", "સંડલ સલાડ", "Bowl", "બાઉલ", "Yellow moong dal, peanuts, coconut, curry leaves, dal vadi crumble, mustard, lime.", "", 295, "mild", ["vegan"]),
            item("bb-asian-zen", "Asian Zen Salad", "એશિયન ઝેન", "Bowl", "બાઉલ", "Tofu, broccoli, water chestnuts, Chinese greens, ginger–soy sesame vinaigrette.", "", 315, "mild", ["vegan"]),
        ],
    ),
    cat(
        "fries-dosa",
        "Fries, Tempura & Benne Dosa Corner",
        "ફ્રાઇઝ, ટેમ્પુરા અને ડોસા",
        [
            item("fd-bhajia-basket", "The Bombay Bhajia Basket", "ભજિયા બાસ્કેટ", "Basket", "બાસ્કેટ", "Onion, spinach, paneer, cauliflower, potato, chilli pakoras; mint chutney, smoked tomato ketchup.", "", 345, "medium", ["dairy"]),
            item("fd-tokyo-tempura", "Tokyo Tempura Medley", "ટોક્યો ટેમ્પુરા", "Portion", "પોર્શન", "Sweet potato, zucchini, pepper, lotus stem, beans; tentsuyu, wasabi mayo.", "", 385, "mild", ["vegan"]),
            item("fd-cuore-fries", "Cuore Fries Selection", "ક્યોરે ફ્રાઇઝ", "Large", "મોટું", "Classic salted, peri peri, or cheese & roasted garlic — dips.", "", 265, "mild", ["vegan"]),
            item("fd-classic-benne", "Classic Benne Dosa", "ક્લાસિક બેન્ને ડોસા", "1 dosa", "૧ ડોસા", "Bengaluru butter dosa, coconut chutney, potato palya.", "", 285, "mild", ["dairy"]),
            item("fd-masala-benne", "Masala Benne Dosa", "મસાલા બેન્ને ડોસા", "1 dosa", "૧ ડોસા", "Butter-roasted dosa, spiced potato masala and onions.", "", 295, "medium", ["dairy"]),
            item("fd-ghee-podi-benne", "Ghee Podi Benne Dosa", "ઘી પોડી બેન્ને", "1 dosa", "૧ ડોસા", "Ghee-brushed dosa with spicy podi masala.", "", 295, "medium", ["dairy"]),
            item("fd-avocado-benne", "Avocado Benne Masala", "એવોકાડો બેન્ને", "1 dosa", "૧ ડોસા", "Butter-tossed avocado, coconut, mustard, curry leaves, podi warmth.", "", 345, "mild", ["dairy"]),
        ],
    ),
    cat(
        "pizza",
        "Artisan Pizza Collection",
        "આર્ટિઝન પિઝા",
        [
            item("pz-margherita", "Margherita D'Oro", "માર્ગેરિટા ડી ઓરો", '10" pizza', '૧૦" પિઝા', "San Marzano tomato, buffalo mozzarella, basil, Cuore olive oil.", "", 495, "mild", ["dairy"]),
            item("pz-paneer-romana", "Paneer Tikka Romana", "પનીર ટિક્કા રોમાના", '10" pizza', '૧૦"', "Paneer tikka, peppers, kasundi cream, roasted onions, corn, mozzarella.", "", 525, "medium", ["dairy"]),
            item("pz-goan-peri", "Goan Peri Peri Paradiso", "ગોવન પેરી પેરી", '10"', '૧૦"', "Peri-peri sauce, charred pineapple, paneer, peppers, pickled onions, kokum reduction.", "", 535, "spicy", ["dairy"]),
            item("pz-greek-garden", "Greek Garden Symphony", "ગ્રીક ગાર્ડન", '10"', '૧૦"', "Feta, Kalamata olives, cherry tomatoes, roasted garlic, pine nuts, oregano, EVOO.", "", 515, "mild", ["dairy", "nuts"]),
            item("pz-bosco-bianco", "Bosco Bianco", "બોસ્કો બિયાન્કો", '10"', '૧૦"', "White sauce, wild mushrooms, roasted garlic, arugula, basil, parmesan, truffle oil.", "", 545, "mild", ["dairy"]),
            item("pz-quattro", "Quattro Formaggi di Cuore", "ક્વાટ્રો ફોર્માજી", '10"', '૧૦"', "Mozzarella, cheddar, ricotta, parmesan, roasted garlic, walnuts, honey, basil.", "", 555, "mild", ["dairy", "nuts"]),
            item("pz-blu-burrata", "Blu & Burrata Alfresco", "બ્લુ બુરાતા", '10"', '૧૦"', "Cream base, burrata, blueberries, sundried tomato, marinara drizzle, pine nuts.", "", 565, "mild", ["dairy", "nuts"]),
            item("pz-verde", "Verde Primavera", "વેર્ડે પ્રિમાવેરા", '10"', '૧૦"', "Pesto, zucchini, asparagus, artichokes, cherry tomato, micro basil.", "", 525, "mild", ["dairy"]),
        ],
    ),
    cat(
        "dimsum-sushi",
        "Dim Sum & Sushi",
        "ડિમ સમ અને સુશી",
        [
            item("ds-crystal-dumplings", "Edamame & Water Chestnut Crystal Dumplings", "ક્રિસ્ટલ ડમ્પલિંગ", "6 pcs", "૬ નગ", "Steamed dumplings; chilli garlic dip, scallion oil.", "", 385, "mild", ["vegan"]),
            item("ds-thai-gyoza", "Thai Basil & Burnt Garlic Gyoza", "થાઇ બેઝિલ ગ્યોઝા", "5 pcs", "૫ નગ", "Glass noodles, tofu, Thai basil; burnt garlic chilli glaze.", "", 395, "medium", ["vegan"]),
            item("ds-golden-curry-dimsum", "Golden Curry Vegetable Dim Sum", "ગોલ્ડન કરી ડિમ સમ", "Bowl", "બાઉલ", "Dim sums in fragrant yellow coconut curry.", "", 415, "mild", ["vegan"]),
            item("ds-tempura-roll", "The Tempura Roll", "ટેમ્પુરા રોલ", "8 pcs", "૮ નગ", "Bell peppers, zucchini, tempura crisps, sriracha mayo, chilli threads.", "", 425, "medium", ["vegan"]),
            item("ds-avocado-maki", "Avocado Asparagus Cream Maki", "એવોકાડો માકી", "8 pcs", "૮ નગ", "Cream cheese, wasabi mayo, soy pearls.", "", 405, "mild", ["dairy"]),
            item("ds-mango-nigiri", "Mango Sriracha Nigiri", "કેરી નિગિરી", "2 pcs", "૨ નગ", "Sushi rice, ripe mango, sriracha glaze.", "", 295, "mild", ["vegan"]),
            item("ds-indigo-ruby", "Indigo & Ruby — A Sushi Duo", "ઇન્ડિગો રૂબી ડ્યુઓ", "12 pcs", "૧૨ નગ", "Blue pea and beetroot rice rolls with avocado, edamame, tempura crunch.", "", 595, "mild", ["dairy"]),
        ],
    ),
    cat(
        "pasta-risotto",
        "Pasta, Risotto & Italian Table",
        "પાસ્તા અને રિસોટો",
        [
            item("pr-wild-mushroom-risotto", "Wild Mushroom Risotto with Truffle Essence", "વાઇલ્ડ મશરૂમ રિસોટો", "Portion", "પોર્શન", "Porcini and shiitake, parmesan, thyme, truffle essence.", "", 545, "mild", ["dairy"]),
            item("pr-lasagna", "Lasagna Bianco & Rosso", "લઝાન્યા", "Portion", "પોર્શન", "Fresh pasta, caponata, spinach–mushroom, basil pomodoro, pesto, parmesan.", "", 525, "mild", ["dairy"]),
            item("pr-pumpkin-risotto", "Pumpkin & Asparagus Risotto", "કોબીજ રિસોટો", "Portion", "પોર્શન", "Arborio, pumpkin, asparagus, tomato broth, olives, capers, parmesan crisp. Add burrata @200 (PDF).", "", 495, "mild", ["dairy"]),
            item("pr-pappardelle-pomodoro", "Pappardelle Pomodoro e Burrata", "પાપરડેલે પોમોડોરો", "320 g", "૩૨૦ ગ્રા", "Tomato–basil, burrata, basil oil, pine nuts, EVOO.", "", 575, "mild", ["dairy", "nuts"]),
            item("pr-tortellini", "Spinach & Walnut Tortellini, Pomodoro Rosa", "ટોર્ટેલીની", "Portion", "પોર્શન", "Emilia-Romagna style; delicate pomodoro rosa.", "", 555, "mild", ["dairy", "nuts"]),
            item("pr-pappardelle-pesto", "Pappardelle Pesto e Burrata", "પેસ્ટો બુરાતા", "320 g", "૩૨૦ ગ્રા", "Basil pesto cream, burrata, basil oil.", "", 585, "mild", ["dairy", "nuts"]),
            item("pr-ravioli-caponata", "Ravioli Caponata, Pesto Rosso", "રેવિયોલી", "Portion", "પોર્શન", "Spicy caponata filling, creamy red pesto, parmesan, tomato confit.", "", 565, "medium", ["dairy"]),
            item("pr-spaghetti-aglio", "Spaghetti Aglio Olio Piccante", "સ્પેગેટી અગ્લિઓ", "Portion", "પોર્શન", "Olive oil, garlic, chilli, parsley, lemon zest.", "", 445, "medium", ["vegan"]),
            item("pr-penne-arrabbiata", "Penne Arrabbiata Rosso", "પેન્ને અરાબિયાટા", "Portion", "પોર્શન", "Fiery tomato reduction, roasted garlic, basil, chilli flakes.", "", 455, "spicy", ["vegan"]),
            item("pr-fettuccine-alfredo", "Fettuccine Alfredo Cuore Style", "ફેટુચીની આલ્ફ્રેડો", "Portion", "પોર્શન", "Parmesan cream, lemon zest, spinach ribbons, roasted almonds.", "", 525, "mild", ["dairy", "nuts"]),
        ],
    ),
    cat(
        "asian",
        "Asian Expressions & Accompaniments",
        "એશિયન વ્યંજન",
        [
            item("as-jasmine-edamame", "Steamed Jasmine Rice with Edamame", "જાસ્મિન ચોખા એડામામે", "Bowl", "બાઉલ", "Fragrant jasmine rice with edamame.", "", 195, "mild", ["vegan"]),
            item("as-sesame-rice", "Sesame Rice", "તલ ચોખા", "Bowl", "", "Toasted sesame tossed rice.", "", 185, "mild", ["vegan"]),
            item("as-burnt-garlic-rice", "Burnt Garlic & Basil Rice", "બર્ન્ટ ગાર્લિક રાઇસ", "Bowl", "", "Wok-style burnt garlic and basil.", "", 195, "mild", ["vegan"]),
            item("as-schezwan-fried-rice", "Schezwan Vegetable Fried Rice", "શેઝવાન ફ્રાઇડ રાઇસ", "Portion", "", "Bold Schezwan vegetables and rice.", "", 345, "spicy", ["vegan"]),
            item("as-burnt-garlic-noodles", "Burnt Garlic Vegetable Noodles", "બર્ન્ટ ગાર્લિક નૂડલ્સ", "Portion", "", "Stir-fried noodles with vegetables.", "", 345, "medium", ["vegan"]),
            item("as-hakka-noodles", "Hakka Noodles", "હક્કા નૂડલ્સ", "Portion", "", "Classic Indo-Chinese hakka noodles.", "", 325, "medium", ["vegan"]),
            item("as-korean-bowl", "Korean Spiced Hot Stone Bowl with Paneer Bulgogi", "કોરિયન હોટ સ્ટોન બાઉલ", "Bowl", "બાઉલ", "Bulgogi-glazed paneer, sticky rice, sesame greens, chilli garlic glaze.", "", 545, "medium", ["dairy"]),
            item("as-lotus-chilli-basil", "Crispy Lotus Stem & Vegetables – Chilli Basil", "લોટસ ચિલી બેઝિલ", "Portion", "", "Wok-tossed lotus and vegetables, Thai basil, chilli oil.", "", 425, "medium", ["vegan"]),
            item("as-tofu-black-pepper", "Silken Tofu & Vegetables – Black Pepper Sauce", "ટોફૂ બ્લેક પેપર", "Portion", "", "Silken tofu, vegetables, black pepper sauce, spring onion, sesame.", "", 415, "mild", ["vegan"]),
            item("as-khow-suey", "Burmese Khow Suey Bowl", "ખાઉ સુય બાઉલ", "Bowl", "બાઉલ", "Coconut–turmeric broth, noodles, vegetables, garlic, peanuts, lime.", "", 485, "medium", ["vegan"]),
            item("as-thai-curry", "Thai Curry & Jasmine Rice (Red or Green)", "થાઇ કરી", "Set", "સેટ", "Lemongrass, galangal, jasmine rice, som tam salad with peanuts.", "", 525, "medium", ["vegan"]),
        ],
    ),
    cat(
        "indian-mains-north",
        "Cuore Regional Indian Mains — Northern Classics",
        "ઉત્તર ભારતીય મેઈન્સ",
        [
            item("in-paneer-makhmali", "Paneer Makhmali Butter Masala", "પનીર મખમલી બટર મસાલા", "Portion + bread", "પોર્શન + રોટી", "Velvety makhani, butter, cream, kasuri methi.", "", 495, "mild", ["dairy"]),
            item("in-kashmiri-rogan", "Kashmiri Rogan-E-Kofta", "કશ્મીરી રોગન એ કોફ્તા", "Portion", "", "Paneer koftas with walnuts, Kashmiri chilli–saffron gravy.", "", 545, "medium", ["dairy", "nuts"]),
            item("in-subz-nawabi", "Subz Nawabi Korma", "સબ્ઝ નવાબી કોર્મા", "Portion", "", "Seasonal vegetables, saffron–cashew korma, rose and kewra.", "", 485, "mild", ["dairy", "nuts"]),
            item("in-aloo-akbari", "Aloo Akbari", "આલુ અકબરી", "Portion", "", "Stuffed aloo tikki, paneer, khoya, Mughli almond–saffron gravy.", "", 465, "mild", ["dairy", "nuts"]),
            item("in-subz-miloni", "Subz Miloni", "સબ્ઝ મિલોની", "Portion", "", "Vegetables and paneer, spinach–methi gravy, Lucknowi spices.", "", 455, "medium", ["dairy"]),
            item("in-dal-bukhara", "Smoky Overnight Dal Bukhara", "દાલ બુખારા", "Portion", "", "Black lentils, butter, cream, charcoal smoke, white butter.", "", 425, "mild", ["dairy"]),
            item("in-awadhi-kathal-biryani", "Awadhi Kathal Biryani", "અવધી કઠાળ બિર્યાની", "Full + raita", "પૂર્ણ + રાયતા", "Dum basmati, young jackfruit, Awadhi spices, boorani raita.", "", 545, "medium", ["dairy"]),
            item("in-pindi-chhole", "Pindi Chhole", "પિંડી છોલે", "Portion", "", "Chickpeas, caramelised onions, tea-smoked depth, house masalas.", "", 365, "medium", ["vegan"]),
        ],
    ),
    cat(
        "indian-mains-west",
        "Western India — Sun, Spice & Soul",
        "પશ્ચિમ ભારતીય મેઈન્સ",
        [
            item("iw-bharli-vangi", "Bharli Vangi", "ભરલી વાંગી", "Portion", "", "Baby brinjals, coconut, peanut, goda masala gravy.", "", 385, "medium", ["vegan"]),
            item("iw-masale-bhat", "Maharashtrian Masale Bhat", "મસાલે ભાત", "Portion", "", "Kolam rice, vegetables, goda masala, jaggery, tamarind, coconut, peanut crumble.", "", 345, "medium", ["vegan"]),
            item("iw-veg-cafreal", "Vegetable Cafreal", "વેજિટેબલ કાફરિયલ", "Portion", "", "Goan green Cafreal masala of herbs, garlic and spice.", "", 395, "medium", ["vegan"]),
            item("iw-amti-dal", "Amti Dal", "આમટી દાળ", "Bowl", "", "Toor dal, tamarind, coconut, jaggery, mustard–curry leaf tempering.", "", 285, "mild", ["vegan"]),
            item("iw-govind-gatta", "Govind Gatta Curry", "ગોવિંદ ગટ્ટા", "Portion", "", "Besan gatta with khoya, saffron yoghurt gravy, ghee, nuts.", "", 425, "mild", ["dairy", "nuts"]),
            item("iw-palak-khichdi", "Palak Tuvar Dal Khichdi", "પાલક ખિચડી", "Bowl", "", "Gujarati-style rice and tuvar dal with spinach, ghee tempering.", "", 315, "mild", ["vegan"]),
            item("iw-kathiyawadi-khichdi", "Kathiyawadi Vadi Vegetable Khichdi", "કાઠિયાવાડી ખિચડી", "Bowl", "", "Rice, moong dal, vegetables, lentil vadis, garlic, ghee, pepper.", "", 335, "medium", ["vegan"]),
            item("iw-kathal-kolhapuri", "Kathal Kolhapuri Rassa", "કઠાળ કોલ્હાપુરી", "Portion", "", "Young jackfruit and potatoes, Kolhapuri spice broth, roasted coconut.", "", 405, "spicy", ["vegan"]),
        ],
    ),
    cat(
        "accompaniments",
        "Rice, Flatbreads & Accompaniments",
        "ચોખા, રોટલી અને સાથે",
        [
            item("ac-hariyali-naan", "Hariyali Naan", "હરિયાળી નાન", "1 pc", "૧ નગ", "From the tandoor — herb-flecked naan.", "", 95, "mild", ["dairy"]),
            item("ac-laccha-paratha", "Laccha / Pudina Paratha", "લચ્છા પરાઠા", "1 pc", "", "Layered flaky paratha.", "", 85, "mild", ["dairy"]),
            item("ac-dhaba-roti", "Dhaba Roti", "ઢાબા રોટી", "1 pc", "", "Rustic wholewheat roti.", "", 65, "mild", ["vegan"]),
            item("ac-missi-roti", "Missi Roti", "મિસ્સી રોટી", "1 pc", "", "Chickpea flour spiced roti.", "", 75, "mild", ["vegan"]),
            item("ac-kulcha", "Kulcha Selection", "કુલચા", "1 pc", "પનીર/આલુ/ડુંગળી/ચીઝ", "Paneer, aloo, onion or cheese kulcha.", "", 115, "mild", ["dairy"]),
            item("ac-phulka", "Phulka / Butter Phulka", "ફુલકા", "2 pcs", "૨ નગ", "Soft wholewheat phulka.", "", 55, "mild", ["vegan"]),
            item("ac-tandoori-roti", "Tandoori / Butter Roti", "તંદૂરી રોટી", "1 pc", "", "Classic tandoori roti.", "", 65, "mild", ["vegan"]),
            item("ac-butter-naan", "Butter Naan", "બટર નાન", "1 pc", "", "Tandoor naan brushed with butter.", "", 85, "mild", ["dairy"]),
            item("ac-garlic-naan", "Garlic Naan", "ગાર્લિક નાન", "1 pc", "", "Naan with roasted garlic.", "", 95, "mild", ["dairy"]),
            item("ac-curd-raita", "Curd & Raita", "દહીં અને રાયતા", "Bowl", "", "Plain curd, tadkewali dahi, or raita — boondi, pineapple, mint, mix veg, boorani.", "", 95, "mild", ["dairy"]),
            item("ac-salad-papad", "Salad & Papad", "સલાડ અને પાપડ", "Portion", "", "Green salad, Maharashtrian koshimbir, masala or roasted/fried papad.", "", 85, "mild", ["vegan"]),
            item("ac-basmati", "Steamed Basmati Rice", "બાસમતી ચોખા", "300 g", "૩૦૦ ગ્રા", "Fragrant long-grain basmati.", "", 145, "mild", ["vegan"]),
            item("ac-ghee-rice", "Ghee Rice", "ઘી ચોખા", "Bowl", "", "Basmati tempered with ghee and mild spices.", "", 165, "mild", ["dairy"]),
            item("ac-jeera-rice", "Jeera Rice", "જીરા ચોખા", "Bowl", "", "Cumin-scented basmati.", "", 155, "mild", ["vegan"]),
            item("ac-peas-pulao", "Peas Pulao", "વટાણા પુલાવ", "Bowl", "", "Basmati with green peas and whole spices.", "", 175, "mild", ["vegan"]),
        ],
    ),
    cat(
        "southern",
        "Southern India — Curry Leaves & Calm",
        "દક્ષિણ ભારતીય મેઈન્સ",
        [
            item("so-neer-dosa", "Neer Dosa (2 pcs)", "નીર ડોસા", "2 pcs", "૨ નગ", "Lacy rice crepes — South Indian accompaniment.", "", 145, "mild", ["vegan"]),
            item("so-appam", "Appam (1 pc)", "અપ્પમ", "1 pc", "૧ નગ", "Fermented rice hopper with soft centre.", "", 95, "mild", ["vegan"]),
            item("so-malabar-parotta", "Malabar Parotta (1 pc)", "પરોટા", "1 pc", "", "Flaky layered Malabar parotta.", "", 85, "mild", ["dairy"]),
            item("so-lemon-curry-rice", "Lemon Curry Leaf Rice", "લીંબુ કડીપત્તા ચોખા", "Bowl", "", "Rice tempered with lemon and curry leaves.", "", 165, "mild", ["vegan"]),
            item("so-mangalorean-gassi", "Mangalorean Vegetable Gassi", "ગાસી", "Portion", "", "Vegetables, roasted coconut, Byadgi chilli masala, coconut oil.", "", 425, "medium", ["vegan"]),
            item("so-parippu", "Parippu Curry", "પરિપ્પુ કરી", "Bowl", "", "Yellow moong dal, coconut milk, curry leaves, ghee tempering.", "", 295, "mild", ["dairy"]),
            item("so-gongura-biryani", "Gongura Paneer Biryani", "ગોંગુરા પનીર બિર્યાની", "Full + raita", "", "Basmati, paneer tikka gongura masala, mint, fried onions, saffron.", "", 525, "medium", ["dairy"]),
            item("so-paneer-chettinad", "Paneer Chettinad", "પનીર ચેટ્ટીનાડ", "Portion", "", "Chettinad masala, black pepper, fennel, roasted coconut, coconut chilli relish.", "", 485, "spicy", ["dairy"]),
            item("so-paneer-ghee-roast", "Paneer Ghee Roast", "પનીર ઘી રોસ્ટ", "Portion", "", "Mangalorean chilli–tamarind masala, curry leaves, ghee.", "", 495, "spicy", ["dairy"]),
        ],
    ),
    cat(
        "downtown",
        "Downtown Essentials & Bread Bowl",
        "ડાઉનટાઉન ફેવરિટ્સ",
        [
            item("dt-soup-bread-bowl", "Soup in a Bread Bowl", "સૂપ બ્રેડ બાઉલ", "1 serving", "૧ સર્વિંગ", "Warm soup served in a hollowed artisan bread bowl — comfort reimagined.", "", 365, "mild", ["dairy"]),
            item("dt-mexican-hotpot", "Mexican Hotpot Rice", "મેક્સિકન હોટપોટ રાઇસ", "Bowl", "", "Spiced Mexican rice, BBQ vegetables, nachos, salsa, cilantro.", "", 425, "medium", ["vegan"]),
            item("dt-ramen", "Downtown Ramen Bowl", "રામેન બાઉલ", "Bowl", "", "Broth, noodles, vegetables — hearty and satisfying.", "", 395, "mild", ["vegan"]),
            item("dt-broccoli-cheddar", "Broccoli Cheddar Soup", "બ્રોકોલી ચેડર સૂપ", "Bowl", "", "Broccoli in classic cheddar velouté.", "", 295, "mild", ["dairy"]),
            item("dt-wellness", "Mediterranean Wellness Platter", "વેલનેસ પ્લેટર", "Platter", "", "Mediterranean vegetables and paneer, EVOO, fine herbs.", "", 445, "mild", ["dairy"]),
            item("dt-nachos", "Downtown Nachos", "નાચોસ", "Sharing", "", "Nachos, refried beans, pico, jalapeños, cheese, sour cream, salsa.", "", 385, "medium", ["dairy"]),
            item("dt-mexican-paneer-roll", "Mexican Paneer Roll Adobo Chilli Sauce", "મેક્સિકન પનીર રોલ", "Portion", "", "Adobo paneer roll, vegetable caponata, mashed potato, chipotle sauce.", "", 455, "medium", ["dairy"]),
            item("dt-pesto-paneer", "Pesto Paneer", "પેસ્ટો પનીર", "Portion", "", "Grilled paneer batons, pesto glaze, parmesan, tomato coulis, olive dust.", "", 425, "mild", ["dairy"]),
            item("dt-crispy-potato", "Crispy Potato & Corn Pesto", "ક્રિસ્પી પોટેટો", "Portion", "", "Potato slices, pesto, crisp corn, red pepper threads.", "", 315, "mild", ["vegan"]),
            item("dt-paneer-methi", "Paneer Tikka Methi Garlic Masala", "પનીર મેથી ગાર્લિક", "Portion", "", "Smoky paneer tikka, rich methi garlic gravy.", "", 485, "medium", ["dairy"]),
            item("dt-lasooni-palak", "Lasooni Palak", "લસૂણી પાલક", "Portion", "", "Spinach gravy, golden crisp garlic.", "", 395, "mild", ["dairy"]),
            item("dt-deccan-biryani", "Deccan Green Masala Biryani", "ડેક્કન ગ્રીન બિર્યાની", "Full + yogurt", "", "Green herb masala dum biryani; turmeric-tempered yogurt.", "", 525, "medium", ["dairy"]),
        ],
    ),
    cat(
        "desserts",
        "Desserts at Cuore",
        "મીઠાઈ",
        [
            item("de-aamras-dome", "Aamras & Coconut Chia Dome", "આમરસ કોકોનટ ચિયા", "Portion", "", "Mango aamras, coconut chia, fresh mango, lime.", "", 345, "mild", ["vegan"]),
            item("de-saffron-rose", "Saffron & Rose Symphony", "કેસર ગુલાબ", "Portion", "", "Saffron mousse, gulkand gel, almond nougatine, cardamom anglaise.", "", 365, "mild", ["dairy", "nuts"]),
            item("de-rasmalai-tres", "Rasmalai Tres Leches", "રસમલાઈ ટ્રેસ લેચેસ", "Portion", "", "Saffron–rose three-milk, pistachio cream, brittle crumble.", "", 355, "mild", ["dairy", "nuts"]),
            item("de-ghewar-cheesecake", "Ghewar Cheesecake with Saffron Cream", "ઘેવર ચીઝકેક", "Portion", "", "Rajasthani ghewar, cheesecake mousse, saffron syrup, pistachio praline.", "", 385, "mild", ["dairy", "nuts"]),
            item("de-cham-cham", "Layers of Cham Cham", "ચમ ચમ લેયર્સ", "Portion", "", "Cham cham, mango, pistachio sandesh, rabdi, fresh mango.", "", 335, "mild", ["dairy", "nuts"]),
            item("de-til-gur-basque", "Til-Gur Basque", "તિલ ગુડ બાસ્ક", "Slice", "", "Basque cheesecake, black sesame til pitha base, jaggery caramel.", "", 365, "mild", ["dairy", "nuts"]),
            item("de-mango-sticky", "Mango Sticky Rice, Lakadong Mango Ice Cream", "કેરી સ્ટિકી રાઇસ", "Portion", "", "Banana leaf coconut sticky rice, mango, namelaka, Lakadong mango ice cream, gel.", "", 375, "mild", ["dairy"]),
            item("de-nolen-gur", "Nolen Gur Kheer Brûlée", "નોલેન ગુડ ખીર બ્રૂલે", "Portion", "", "Date palm jaggery kheer inspiration with brûlée top — winter Bengal soul (PDF section).", "", 345, "mild", ["dairy"]),
            item("de-tiramisu", "Tiramisu, Reimagined", "તિરામિસુ", "Slice", "", "Mascarpone, espresso sponge, cocoa, chocolate tuile.", "", 365, "mild", ["dairy"]),
        ],
    ),
    cat(
        "gelato",
        "Gelato & Dolce Moments",
        "જેલાટો",
        [
            item("ge-brownie", "The Brownie & Rum Affair", "બ્રાઉની રમ", "Portion", "", "Warm brownie, zero-rum brittle gelato, chocolate drizzle, nut crumble.", "", 325, "mild", ["dairy", "nuts"]),
            item("ge-royal-pistachio", "Royal Pistachio", "રોયલ પિસ્તા", "2 scoops", "૨ સ્કૂપ", "Pistachio gelato, toasted nut paste, crumble, gold leaf accents.", "", 335, "mild", ["dairy", "nuts"]),
            item("ge-lakadong-mango", "Lakadong Mango", "લકડોંગ કેરી", "2 scoops", "", "Mango gelato, Lakadong turmeric warmth, rose petals.", "", 295, "mild", ["dairy"]),
            item("ge-midnight-chocolate", "Midnight Belgian Chocolate", "મિડનાઇટ ચોકલેટ", "2 scoops", "", "Deep Belgian chocolate gelato, delicate crumble.", "", 295, "mild", ["dairy"]),
            item("ge-blue-colada", "Blue Colada Bliss", "બ્લુ કોલાડા", "2 scoops", "", "Coconut and pineapple gelato, vibrant blue finish.", "", 285, "mild", ["dairy"]),
        ],
    ),
    cat(
        "beverages",
        "Beverages & Water (per menu terms)",
        "પીણાં",
        [
            item("be-chaas", "Masala Chaas", "મસાલા છાશ", "300 ml", "", "Chilled spiced buttermilk.", "", 95, "mild", ["dairy"]),
            item("be-lime-soda", "Fresh Lime Soda", "લીંબુ સોડા", "350 ml", "", "Sweet, salted or mixed.", "", 125, "mild", ["vegan"]),
            item("be-cold-brew", "Artisan Cold Brew", "કોલ્ડ બ્રૂ", "250 ml", "", "Slow-steeped coffee; optional vanilla oat.", "", 185, "mild", ["vegan"]),
            item("be-masala-chai", "Masala Chai", "મસાલા ચા", "150 ml", "", "House-blend spiced tea with milk.", "", 85, "mild", ["dairy"]),
            item("be-packaged-water", "Packaged Drinking Water", "પેકેજ્ડ પાણી", "750 ml", "", "Served loose; MRP as per jurisdiction (PDF).", "", 45, "mild", ["vegan"]),
            item("be-aerated", "Aerated / Soft Beverage", "સોફ્ટ ડ્રિંક", "300 ml", "", "Synthetic syrups where required — per menu note.", "", 95, "mild", ["vegan"]),
        ],
    ),
]


def main():
    out = {
        "restaurant": {
            "name": "Cuore",
            "tagline": "From the heart, for the soul.",
            "city": "Rajkot",
            "phone": "+91-281-000-0000",
            "reserveUrl": "https://example.com/reserve",
            "whatsapp": "https://wa.me/919876543210",
        },
        "categories": CATEGORIES,
    }
    import os

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base, "data", "menu.js")
    js = "window.CUORE_MENU = " + json.dumps(out, ensure_ascii=False, indent=2) + ";\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(js)
    print("Wrote", path, "items:", sum(len(c["items"]) for c in CATEGORIES))


if __name__ == "__main__":
    main()
