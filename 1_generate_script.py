"""
Step 1: Generate daily Meesho product + promo script
Runs daily via GitHub Actions — uses pre-written Malayalam scripts (no API cost)
"""

import json
from datetime import datetime

# Product pool — high commission categories on Meesho
PRODUCT_POOL = [
    {"name": "Women's Printed Cotton Kurti", "price": "₹399", "category": "ethnic_wear", "commission": "20%"},
    {"name": "Floral Chiffon Saree", "price": "₹549", "category": "saree", "commission": "20%"},
    {"name": "Oxidised Silver Jhumka Earrings", "price": "₹149", "category": "jewellery", "commission": "20%"},
    {"name": "Vitamin C Face Serum", "price": "₹299", "category": "skincare", "commission": "18%"},
    {"name": "Silk Blend Anarkali Suit", "price": "₹699", "category": "ethnic_wear", "commission": "20%"},
    {"name": "Onion Hair Oil with Keratin", "price": "₹199", "category": "haircare", "commission": "18%"},
    {"name": "Palazzo Pants with Kurti Set", "price": "₹499", "category": "ethnic_wear", "commission": "20%"},
    {"name": "Traditional Temple Necklace Set", "price": "₹349", "category": "jewellery", "commission": "20%"},
    {"name": "Cotton Printed Bedsheet Set", "price": "₹449", "category": "home", "commission": "15%"},
    {"name": "Ayurvedic Ubtan Face Pack", "price": "₹179", "category": "skincare", "commission": "18%"},
    {"name": "Embroidered Phulkari Dupatta", "price": "₹299", "category": "ethnic_wear", "commission": "20%"},
    {"name": "Stainless Steel Kitchen Organizer Set", "price": "₹399", "category": "kitchen", "commission": "15%"},
    {"name": "Casual Rayon Maxi Dress", "price": "₹499", "category": "western_wear", "commission": "20%"},
    {"name": "Gold Plated Bangles Set of 12", "price": "₹249", "category": "jewellery", "commission": "20%"},
    {"name": "Sandal & Turmeric Face Wash", "price": "₹149", "category": "skincare", "commission": "18%"},
]

# Pre-written Malayalam promo scripts — one per product, natural conversational tone
SCRIPTS = [
    # 0 — Printed Cotton Kurti ₹399
    "കൂട്ടുകാരേ, ഈ Meesho കുർത്തി കണ്ടോ? കോട്ടൺ fabric ആണ്, super comfortable. Design വളരെ beautiful ആണ്. വെറും മുന്നൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപയ്ക്ക് ഇത് കിട്ടും! Quality നോക്കിയാൽ price വളരെ reasonable ആണ്. ഇത് വേണോ? താഴെ LINK എന്ന് comment ചെയ്യൂ, link അയക്കാം!",

    # 1 — Floral Chiffon Saree ₹549
    "ഇന്ന് ഒരു gorgeous saree കാണിക്കാം. Chiffon fabric, floral print — absolutely stunning! Party ആയാലും functions ആയാലും perfect. വെറും അഞ്ഞൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ മാത്രം. Meesho-ൽ ഇത്ര beautiful saree ഇത്ര കുറഞ്ഞ price-ൽ കിട്ടുന്നത് believe ആകുന്നില്ല! LINK comment ചെയ്‌താൽ ഞാൻ link അയക്കാം.",

    # 2 — Oxidised Silver Jhumka ₹149
    "ഈ jhumka earrings കണ്ടോ? Oxidised silver finish, traditional look. Kurti-യോടും saree-യോടും equally well match ആകും. Price? വെറും നൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ! Seriously, ഇത്ര beautiful jewellery ഇത്ര കുറഞ്ഞ price-ൽ! LINK comment ചെയ്യൂ — link DM ആയി വരും.",

    # 3 — Vitamin C Face Serum ₹299
    "Glowing skin വേണോ? ഈ Vitamin C serum try ചെയ്തോ? Dark spots കുറഞ്ഞ് skin bright ആകും. Daily use ചെയ്‌താൽ difference കാണാം. Meesho-ൽ വെറും இருനൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ. Skincare-ൽ ഇത്ര value for money product കിട്ടില്ല! LINK comment ചെയ്‌താൽ link അയക്കാം!",

    # 4 — Silk Blend Anarkali ₹699
    "ഈ Anarkali suit കണ്ടോ? Silk blend fabric, full flared — festivals-നും weddings-നും perfect! ആറ്റൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ മാത്രം. ഇത്ര elegant dress ഇത്ര affordable price-ൽ — Meesho മാത്രം! Order ചെയ്യണോ? LINK comment ചെയ്യൂ!",

    # 5 — Onion Hair Oil ₹199
    "Hair fall ഉണ്ടോ? ഈ onion hair oil with keratin try ചെയ്തോ? Regular use ചെയ്‌താൽ hair strong ആകും, fall കുറയും. വെറും നൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ. Natural ingredients, no harmful chemicals. LINK comment ചെയ്‌താൽ link DM ചെയ്യാം!",

    # 6 — Palazzo Kurti Set ₹499
    "ഈ palazzo set super trendy ആണ്! Kurti with matching palazzo — complete look ready. Casual outings-നും office-നും perfect. Rayon fabric ആണ്, വളരെ comfortable. വെറും നാനൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ! Set ആയി കിട്ടുന്നതുകൊണ്ട് matching worry ഇല്ല. LINK comment ചെയ്യൂ!",

    # 7 — Temple Necklace Set ₹349
    "ഈ temple necklace set കണ്ടോ? Gold plated, traditional design — saree-യോട് perfect match! Functions-നും pooja-യ്ക്കും wear ചെയ്യാം. മൂന്നൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ മാത്രം. Bridal look ready ആക്കാൻ ഇതൊന്നു മതി. LINK comment ചെയ്‌താൽ link അയക്കാം!",

    # 8 — Cotton Bedsheet Set ₹449
    "Bedroom refresh ചെയ്യണോ? ഈ cotton printed bedsheet set beautiful ആണ്! Double bed size, pillow covers included. Colors very vibrant, wash ചെയ്‌തിട്ടും fade ആകില്ല. നാനൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ — set ആയി! LINK comment ചെയ്‌താൽ link send ചെയ്യാം.",

    # 9 — Ubtan Face Pack ₹179
    "Parlour-ൽ പോകാൻ time ഇല്ലേ? ഈ ayurvedic ubtan face pack home-ൽ use ചെയ്തോ! Turmeric, sandalwood, natural ingredients. Skin glow ആകും, tan പോകും. വെറും നൂറ്റി എഴുപത്തൊൻപത് രൂപ! Weekly once use ചെയ്‌താൽ difference കാണാം. LINK comment ചെയ്‌താൽ link DM ആയി വരും!",

    # 10 — Phulkari Dupatta ₹299
    "ഈ phulkari dupatta കണ്ടോ? Embroidery work too beautiful! Suits, kurtis — ഏതിനോടും wear ചെയ്യാം. Instant festive look ready! വെറും இருனൂറ്റி തൊണ്ണൂറ്റൊൻപത് രൂപ. Handcraft lovers-ക്ക് ഇത് miss ചെയ്യരുത്. LINK comment ചെയ്‌താൽ link അയക്കാം!",

    # 11 — Kitchen Organizer Set ₹399
    "Kitchen cluttered ആണോ? ഈ stainless steel organizer set try ചെയ്തോ! Rust proof, easy to clean. Counter space neat ആകും. Spice boxes, containers — complete set. മൂന്നൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ. Quality നല്ലതാണ്, long lasting. LINK comment ചെയ്‌താൽ link send ചെയ്യാം!",

    # 12 — Rayon Maxi Dress ₹499
    "ഈ maxi dress too cute! Rayon fabric ആണ്, breezy and comfortable — summer perfect. Floral print, flowy design. Beach trips-നും casual outings-നും super! നാനൂറ്റി തൊണ്ണൂറ്റൊൻപത് രൂപ. Western look ഇഷ്ടമുള്ളവർക്ക് ഇത് definite must-have! LINK comment ചെയ്യൂ!",

    # 13 — Gold Plated Bangles ₹249
    "ഈ gold plated bangles set കണ്ടോ? 12 bangles — full set! Traditional look, functions-നും daily wear-നും. Colour fade ആകാൻ time എടുക്കും. ഇരുനൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ. Bangles lovers-ക്ക് ഇത് miss ചെയ്യരുത്! LINK comment ചെയ്‌താൽ link DM ചെയ്യാം.",

    # 14 — Sandal Turmeric Face Wash ₹149
    "Daily face wash change ചെയ്യണോ? ഈ sandal and turmeric face wash try ചെയ്തോ! Natural ingredients, skin gentle ആണ്. Fresh feeling, glow skin. വെറും നൂറ്റി നാൽപ്പത്തൊൻപത് രൂപ. Chemical-free, everyone can use it. LINK comment ചെയ്‌താൽ link send ചെയ്യാം!",
]


def pick_todays_product():
    """Pick a product — rotates daily so no repeats for 15 days"""
    day_of_year = datetime.now().timetuple().tm_yday
    index = day_of_year % len(PRODUCT_POOL)
    return PRODUCT_POOL[index], SCRIPTS[index]


def main():
    product, script = pick_todays_product()
    print(f"Today's product: {product['name']} | {product['price']} | {product['commission']} commission")
    print(f"\nScript:\n{script}")

    output = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "product": product,
        "script": script
    }

    os.makedirs("output", exist_ok=True)
    with open("pipeline_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    with open(f"output/script.txt", "w", encoding="utf-8") as f:
        f.write(script)

    print("\n✅ Saved to pipeline_data.json and output/script.txt")
    return output


if __name__ == "__main__":
    import os
    main()
