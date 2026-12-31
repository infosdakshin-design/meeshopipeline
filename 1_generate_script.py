"""
Step 1: Generate daily Meesho product + promo script using Claude API
Runs daily via GitHub Actions
"""

import anthropic
import json
import random
from datetime import datetime
import os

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

SCRIPT_PROMPT = """You are a South Indian woman in her 30s, a friendly and relatable Instagram content creator.
Write a 30-second promotional script in Malayalam for the following Meesho product.

Product: {product_name}
Price: {price}
Commission: {commission}

Requirements:
- Warm, conversational tone — like talking to a friend
- Mention the price clearly
- Create excitement and urgency
- End with a call to action: tell viewers to comment "LINK" to get the product link
- Keep it natural, not salesy
- Maximum 80 words in Malayalam
- Include one English word or phrase naturally (viewers relate to this)
- Do NOT include hashtags or emojis in the script itself

Return ONLY the Malayalam script text, nothing else."""


def pick_todays_product():
    """Pick a product — rotates daily so no repeats for 15 days"""
    day_of_year = datetime.now().timetuple().tm_yday
    index = day_of_year % len(PRODUCT_POOL)
    return PRODUCT_POOL[index]


def generate_script(product: dict) -> str:
    """Call Claude API to generate the promo script"""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": SCRIPT_PROMPT.format(
                    product_name=product["name"],
                    price=product["price"],
                    commission=product["commission"]
                )
            }
        ]
    )
    return message.content[0].text.strip()


def main():
    product = pick_todays_product()
    print(f"Today's product: {product['name']} | {product['price']} | {product['commission']} commission")

    script = generate_script(product)
    print(f"\nGenerated script:\n{script}")

    # Save output for next steps in pipeline
    output = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "product": product,
        "script": script
    }

    with open("pipeline_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("\n✅ Saved to pipeline_data.json")
    return output


if __name__ == "__main__":
    main()
