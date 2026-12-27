"""
Comprehensive waste category knowledge base and material-to-category mapper.

Covers all 8 EcoScan AI waste streams:
- Dry Waste
- Wet Waste
- Paper Waste
- Plastic Waste
- Metal Waste
- Glass Waste
- E-Waste
- Hazardous Waste
"""

from __future__ import annotations

from typing import Dict, List

WASTE_CATEGORIES: Dict[str, Dict] = {
    "Dry Waste": {
        "name": "Dry Waste",
        "bin_name": "Blue Dry Bin",
        "bin_color": "Blue",
        "recyclable": "Conditionally Recyclable",
        "description": "Non-biodegradable household items such as textiles, rubber, ceramics, wood scraps, and mixed dry packaging.",
        "recycling_info": "Clean dry waste can be sorted at a Material Recovery Facility (MRF) into recoverable fibers, textiles, and reusable materials.",
        "disposal_instructions": [
            "Ensure the item is completely dry and free of food or liquid residue.",
            "Keep separate from wet organic kitchen waste.",
            "Donate clean clothes, bags, or shoes in usable condition before discarding.",
            "Place remaining dry non-hazardous waste into the Blue Dry Bin.",
        ],
        "eco_tip": "Reuse sturdy boxes, cloth bags, and jars at home before sending them to the waste stream.",
        "examples": ["shoes", "clothes", "rubber", "backpack", "umbrella", "wood", "ceramic"],
    },
    "Wet Waste": {
        "name": "Wet Waste",
        "bin_name": "Green Compost Bin",
        "bin_color": "Green",
        "recyclable": "Compostable",
        "description": "Biodegradable kitchen scraps, fruit & vegetable peels, coffee grounds, flowers, and organic garden waste.",
        "recycling_info": "Wet waste breaks down naturally into nutrient-rich compost or biogas instead of generating landfill methane.",
        "disposal_instructions": [
            "Remove any plastic stickers, rubber bands, or foil packaging first.",
            "Drain excess liquids to prevent odor and bin leakage.",
            "Place directly into the Green Compost Bin or a home compost pit.",
            "Keep the bin covered to minimize pests and moisture.",
        ],
        "eco_tip": "Composting kitchen scraps at home can reduce household landfill waste by up to 35%.",
        "examples": ["banana", "apple", "orange", "vegetable peel", "bread", "coffee grounds", "leaf"],
    },
    "Paper Waste": {
        "name": "Paper Waste",
        "bin_name": "Blue Paper Bin",
        "bin_color": "Blue",
        "recyclable": "Yes – Highly Recyclable",
        "description": "Clean newspapers, corrugated cardboard boxes, notebooks, office sheets, magazines, and paper bags.",
        "recycling_info": "Clean paper fibers can be recycled 5 to 7 times, saving trees, water, and manufacturing energy.",
        "disposal_instructions": [
            "Flatten cardboard cartons to save collection and truck space.",
            "Remove plastic tape, bubble wrap, or spiral bindings when practical.",
            "Ensure paper is dry and free of heavy grease or food stains.",
            "Place into the Blue Paper / Dry Recyclables Bin.",
        ],
        "eco_tip": "Grease-soaked paper (like oily pizza box bottoms) should go to compost or general waste instead of paper recycling.",
        "examples": ["cardboard", "carton", "newspaper", "book", "envelope", "magazine", "paper bag"],
    },
    "Plastic Waste": {
        "name": "Plastic Waste",
        "bin_name": "Blue Plastic Bin",
        "bin_color": "Blue",
        "recyclable": "Yes – Check Resin Code",
        "description": "PET water/soda bottles, HDPE jugs, shampoo containers, tubs, clean rigid plastics, and plastic packaging.",
        "recycling_info": "PET (#1) and HDPE (#2) plastics are widely recycled into new bottles, fibers, and durable outdoor products.",
        "disposal_instructions": [
            "Empty all liquids and give the container a quick rinse.",
            "Check the bottom recycling triangle (#1 PET, #2 HDPE, #5 PP).",
            "Crush plastic bottles gently to reduce volume.",
            "Place clean plastics into the Blue Plastic / Dry Recyclables Bin.",
        ],
        "eco_tip": "Switch to a reusable stainless-steel or glass bottle to avoid hundreds of single-use PET bottles every year.",
        "examples": ["water bottle", "plastic jug", "soap dispenser", "tupperware", "bucket", "cup"],
    },
    "Metal Waste": {
        "name": "Metal Waste",
        "bin_name": "Yellow Metal Bin",
        "bin_color": "Yellow",
        "recyclable": "Yes – Infinitely Recyclable",
        "description": "Aluminum beverage cans, tin food cans, steel lids, metal cookware, cutlery, and clean aluminum foil.",
        "recycling_info": "Aluminum and steel can be recycled infinitely with zero loss in quality—recycling cans saves ~95% energy vs. mining new ore.",
        "disposal_instructions": [
            "Empty and rinse cans to remove food or sugary drink residue.",
            "Watch out for sharp rims on opened tin cans (tuck lid safely inside).",
            "Scrunch clean aluminum foil into a golf-ball-sized lump so sorters capture it.",
            "Place in the Yellow Metal Bin or local scrap metal recycling stream.",
        ],
        "eco_tip": "A single recycled aluminum can saves enough electricity to run a TV for nearly 3 hours.",
        "examples": ["soda can", "tin can", "aluminum foil", "frying pan", "pot", "spoon", "kettle"],
    },
    "Glass Waste": {
        "name": "Glass Waste",
        "bin_name": "Green/Clear Glass Bin",
        "bin_color": "Green",
        "recyclable": "Yes – Infinitely Recyclable",
        "description": "Glass beverage bottles, jam/sauce jars, glass containers, and clean clear, green, or amber glass.",
        "recycling_info": "Glass is 100% endlessly recyclable without purity loss when kept clean and separate from ceramics or heat-resistant Pyrex.",
        "disposal_instructions": [
            "Empty and lightly rinse jars and bottles.",
            "Remove metal or plastic lids and recycle them separately.",
            "Do not mix broken drinking glasses, mirrors, or bulbs into container glass recycling.",
            "Place gently into the Glass Bin (wrap broken pieces securely in newspaper and label).",
        ],
        "eco_tip": "Reusing sturdy glass jars for pantry storage saves energy even before recycling.",
        "examples": ["wine bottle", "beer bottle", "glass jar", "goblet", "perfume bottle", "vase"],
    },
    "E-Waste": {
        "name": "E-Waste",
        "bin_name": "E-Waste Collection Box",
        "bin_color": "Purple",
        "recyclable": "Specialist Recovery",
        "description": "Smartphones, laptops, keyboards, mice, monitors, cables, chargers, circuit boards, and small electronic devices.",
        "recycling_info": "Electronics contain valuable recoverable copper, gold, and rare earths—plus toxic lead and mercury if landfilled.",
        "disposal_instructions": [
            "Back up and factory-reset personal data before recycling phones or computers.",
            "Never throw electronics in regular household wet or dry bins.",
            "Remove loose batteries if detachable and recycle them separately.",
            "Drop off at a certified E-Waste Collection Center or retailer take-back program.",
        ],
        "eco_tip": "Repairing or donating working electronics dramatically lowers the carbon footprint of new manufacturing.",
        "examples": ["laptop", "smartphone", "keyboard", "mouse", "monitor", "printer", "camera", "speaker"],
    },
    "Hazardous Waste": {
        "name": "Hazardous Waste",
        "bin_name": "Red Hazardous Bin",
        "bin_color": "Red",
        "recyclable": "No – Safe Disposal Only",
        "description": "Batteries, paint cans, aerosols, syringes, expired medicines, pesticides, fluorescent bulbs, and chemical cleaners.",
        "recycling_info": "Hazardous materials must be treated or neutralized by licensed facilities to prevent fires, poisoning, and groundwater contamination.",
        "disposal_instructions": [
            "Keep the item sealed in its original labeled container—never mix chemicals.",
            "Wear gloves if handling leaking batteries, solvents, or sharp medical waste.",
            "Never pour paints, oils, or medicines down sinks or storm drains.",
            "Deliver to the Red Hazardous Bin or your municipal hazardous waste depot.",
        ],
        "eco_tip": "Switch to rechargeable batteries and non-toxic plant-based household cleaners to shrink hazardous waste.",
        "examples": ["battery", "syringe", "medicine", "paint", "aerosol", "pesticide", "light bulb", "lighter"],
    },
}

UNKNOWN_INFO: Dict = {
    "name": "Unknown",
    "bin_name": "Hold & Verify",
    "bin_color": "Black",
    "recyclable": "Unable to Determine",
    "description": "The AI could not confidently identify this waste item.",
    "recycling_info": "Please rescan the item in clear lighting with a plain background before disposing.",
    "disposal_instructions": [
        "Hold the camera steady and move slightly closer to the item.",
        "Ensure good natural or indoor lighting with minimal shadows.",
        "Frame a single waste item centered in the photo and scan again.",
    ],
    "eco_tip": "Check the product packaging for local recycling symbols (#1–#7, compostable, or e-waste icon).",
}

# Ordered keyword rules (higher-priority hazardous / e-waste checked carefully)
CATEGORY_KEYWORDS: List[tuple[str, List[str]]] = [
    (
        "Hazardous Waste",
        [
            "battery", "syringe", "pill", "medicine", "capsule", "chemical", "poison",
            "pesticide", "paint", "aerosol", "spray can", "oil", "gasoline", "lighter",
            "matchstick", "thermometer", "fluorescent", "neon", "bulb", "lamp", "torch",
            "bleach", "detergent", "fire extinguisher", "mask", "bandage", "plaster",
            "insecticide", "nail polish", "perfume", "sanitizer", "solvent", "propane",
            "jerrycan", "oil filter",
        ],
    ),
    (
        "E-Waste",
        [
            "laptop", "notebook computer", "desktop", "computer", "monitor", "screen",
            "keyboard", "mouse", "cellular", "cell phone", "smartphone", "iphone",
            "telephone", "dial telephone", "ipod", "tablet", "radio", "tape player",
            "cassette", "cd player", "tv", "television", "remote control", "printer",
            "scanner", "projector", "modem", "router", "hard disc", "disk", "usb",
            "speaker", "loudspeaker", "microphone", "headphone", "earphone", "camera",
            "reflex camera", "polaroid", "webcam", "joystick", "gamepad", "calculator",
            "watch", "digital watch", "clock", "hair dryer", "iron", "toaster", "microwave",
            "vacuum", "fan", "electric", "adapter", "charger", "cable", "wire", "plug",
            "switch", "circuit", "electronic", "motherboard", "battery pack", "power strip",
            "extension cord", "console", "sewing machine", "scale", "drone",
        ],
    ),
    (
        "Wet Waste",
        [
            "banana", "apple", "orange", "lemon", "lime", "fig", "pineapple", "strawberry",
            "pomegranate", "jackfruit", "custard apple", "mango", "grape", "peach", "pear",
            "plum", "melon", "watermelon", "coconut", "avocado", "berry", "fruit", "peel",
            "vegetable", "broccoli", "cauliflower", "cabbage", "carrot", "potato", "onion",
            "tomato", "cucumber", "zucchini", "squash", "pumpkin", "eggplant", "pepper",
            "bell pepper", "mushroom", "lettuce", "spinach", "corn", "artichoke", "celery",
            "radish", "turnip", "pea", "bean", "bread", "bagel", "pretzel", "croissant",
            "pizza", "burger", "cheeseburger", "hotdog", "sandwich", "burrito", "taco",
            "pasta", "rice", "noodle", "soup", "salad", "cake", "cookie", "donut", "pie",
            "egg", "meat", "fish", "chicken", "cheese", "butter", "food", "leaf", "leaves",
            "flower", "daisy", "rose", "sunflower", "plant", "grass", "branch", "acorn",
            "espresso", "coffee", "tea", "compost", "organic", "biological", "guacamole",
            "consomme", "meat loaf", "carbonara", "trifle", "ice cream", "sorbet",
        ],
    ),
    (
        "Glass Waste",
        [
            "wine bottle", "beer bottle", "pop bottle", "glass bottle", "whiskey",
            "water jug", "goblet", "wineglass", "cocktail", "beaker", "flask", "vial",
            "glass jar", "jar", "mason", "pitcher", "carafe", "vase", "hourglass",
            "mirror", "magnifying glass", "sunglass", "spectacles", "eyeglasses",
            "window", "crystal", "glassware", "glass",
        ],
    ),
    (
        "Metal Waste",
        [
            "soda can", "beer can", "tin can", "can", "foil", "aluminum", "aluminium",
            "steel", "iron", "copper", "brass", "metal", "frying pan", "skillet", "wok",
            "saucepan", "pot", "cauldron", "kettle", "teapot", "ladle", "spatula",
            "spoon", "fork", "knife", "cleaver", "scissors", "wrench", "hammer",
            "screwdriver", "pliers", "saw", "nail", "screw", "bolt", "chain", "padlock",
            "key", "safe", "bucket", "milk can", "tray", "lid", "cap", "can opener",
            "corkscrew", "whistle", "bell", "coin", "pan", "grater", "strainer", "toaster",
            "dumbbell", "barbell", "bicycle", "wheel", "rim", "pipe", "barrel", "drum",
        ],
    ),
    (
        "Paper Waste",
        [
            "cardboard", "carton", "corrugated", "paper", "newspaper", "magazine",
            "comic", "book", "bookjacket", "notebook", "binder", "envelope", "menu",
            "letter", "brochure", "pamphlet", "poster", "flyer", "receipt", "ticket",
            "tissue", "napkin", "towel", "toilet tissue", "origami", "paper bag",
            "paper cup", "packet", "parcel", "box", "crate", "mailbox",
        ],
    ),
    (
        "Plastic Waste",
        [
            "water bottle", "plastic bottle", "pill bottle", "lotion", "soap dispenser",
            "shampoo", "bottle", "jug", "tub", "cup", "mug", "plastic bag", "shopping bag",
            "grocery", "bucket", "pail", "bowl", "plate", "straw", "toothbrush", "comb",
            "hanger", "container", "tupperware", "bin", "trash", "ashcan", "garbage",
            "wastebin", "toy", "lego", "ball", "frisbee", "balloon", "pen", "marker",
            "ruler", "crate", "cooler", "helmet", "goggle", "flip-flop", "sandal",
            "wrapper", "film", "vinyl", "poly", "plastic",
        ],
    ),
    (
        "Dry Waste",
        [
            "shoe", "sneaker", "boot", "loafer", "sock", "glove", "hat", "cap", "shirt",
            "jersey", "jacket", "coat", "dress", "jean", "trouser", "towel", "cloth",
            "fabric", "textile", "leather", "backpack", "purse", "wallet", "handbag",
            "suitcase", "luggage", "umbrella", "carpet", "rug", "mat", "pillow",
            "blanket", "sponge", "broom", "mop", "brush", "rubber", "tire", "wood",
            "plank", "furniture", "chair", "table", "sofa", "couch", "pottery", "ceramic",
            "brick", "tile", "rope", "string", "candle", "soap", "dry", "trash",
        ],
    ),
]


def map_label_to_category(raw_label: str) -> str:
    """Map an ImageNet / YOLO / custom dataset label to one of the 8 EcoScan categories."""
    if not raw_label:
        return "Dry Waste"
    normalized = raw_label.lower().replace("_", " ").replace("-", " ").strip()

    # Exact category name match (for custom fine-tuned 8-class models)
    for category_name in WASTE_CATEGORIES:
        if normalized == category_name.lower():
            return category_name

    # TrashNet / Garbage-12 style aliases
    direct_aliases = {
        "cardboard": "Paper Waste",
        "paper": "Paper Waste",
        "plastic": "Plastic Waste",
        "metal": "Metal Waste",
        "brown-glass": "Glass Waste",
        "green-glass": "Glass Waste",
        "white-glass": "Glass Waste",
        "glass": "Glass Waste",
        "organic": "Wet Waste",
        "biological": "Wet Waste",
        "compost": "Wet Waste",
        "wet": "Wet Waste",
        "e-waste": "E-Waste",
        "ewaste": "E-Waste",
        "electronics": "E-Waste",
        "electronic": "E-Waste",
        "battery": "Hazardous Waste",
        "hazardous": "Hazardous Waste",
        "medical": "Hazardous Waste",
        "clothes": "Dry Waste",
        "shoes": "Dry Waste",
        "trash": "Dry Waste",
        "dry": "Dry Waste",
    }
    if normalized in direct_aliases:
        return direct_aliases[normalized]

    # Check keyword rules
    for category_name, keywords in CATEGORY_KEYWORDS:
        for kw in keywords:
            if kw in normalized:
                return category_name

    return "Dry Waste"


def format_material_name(raw_label: str) -> str:
    """Convert raw model class names like 'water_bottle' to clean title case."""
    cleaned = raw_label.replace("_", " ").replace("-", " ").strip()
    return " ".join(word.capitalize() for word in cleaned.split()) if cleaned else "Unknown Material"


def get_category_details(category_name: str) -> Dict:
    return WASTE_CATEGORIES.get(category_name, UNKNOWN_INFO)


def list_all_categories() -> List[Dict]:
    return list(WASTE_CATEGORIES.values())
