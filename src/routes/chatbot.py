import re

from flask import Blueprint
from sqlalchemy import or_

from src.config import GROQ_API_KEY, db
from src.models import Categories, Product_inventory, Products, Products_variants

chatbot_bp = Blueprint('chatbot', __name__)

try:
    from groq import Groq
except ImportError:  # pragma: no cover
    Groq = None

MODEL_NAME = "openai/gpt-oss-20b"
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY and Groq else None


def _normalize_text(value):
    return re.sub(r'[^a-z0-9\s]', ' ', (value or '').lower()).strip()


def _store_product_answer(query):
    q = _normalize_text(query)

    if not q:
        return "Please contact us at support@engine.pk"

    answers = []

    payment_keywords = ['cash on delivery', 'cod', 'payment', 'stripe', 'credit card', 'debit card']
    if any(keyword in q for keyword in payment_keywords):
        answers.append("We accept credit and debit cards, cash on delivery, and secure Stripe payments.")

    if any(keyword in q for keyword in ['shipping', 'deliver', 'delivery', 'charge', 'charges', 'cost']) and not any(keyword in q for keyword in payment_keywords):
        if 'free' in q and ('5000' in q or 'pkr 5000' in q or '5000pkr' in q):
            answers.append("Yes, free shipping is available on orders above PKR 5,000.")
        else:
            answers.append("Shipping is free above PKR 5,000. Standard delivery takes 3-5 business days across Pakistan.")

    if any(keyword in q for keyword in ['return', 'exchange', 'refund']):
        answers.append("We have a 30-day return policy. Items must be unused and in original packaging.")

    if any(keyword in q for keyword in ['order', 'track', 'cancel']):
        answers.append("Order confirmation is sent by email, orders can be tracked with the order ID, and you can cancel within 24 hours.")

    if any(keyword in q for keyword in ['girls', 'girl', 'kids', 'kid', 'women', 'men']):
        product_type = 'girls' if any(word in q for word in ['girls', 'girl', 'kids', 'kid']) else 'store'
        color_white = 'white' in q
        top_keywords = any(word in q for word in ['top', 'tops', 'shirt', 'shirts'])

        if color_white and top_keywords and product_type == 'girls':
            catalog = _catalog_products_for_audience('girls')
            matches = []
            for product in catalog:
                name = _normalize_text(product.product_name)
                if 'top' in name or 'shirt' in name or 'tee' in name or 'kurti' in name:
                    matches.append(product.product_name)

            if matches:
                answers.append(f"Yes, white girls and kids tops are available in our catalog, including: {', '.join(matches[:3])}.")
                return " ".join(answers[:2])
            answers.append("We currently have girls tops in stock, and white options may vary by size. Please contact us at support@engine.pk for exact availability.")

    if any(keyword in q for keyword in ['girls', 'girl', 'women', 'men', 'kids', 'kid']):
        audience = 'girls' if any(word in q for word in ['girls', 'girl', 'kids', 'kid']) else 'women' if 'women' in q else 'men' if 'men' in q else 'girls'
        catalog = _catalog_products_for_audience(audience)
        product_names = [p.product_name for p in catalog[:3]]
        if product_names:
            answers.append(f"We offer items such as: {', '.join(product_names)}.")
        else:
            answers.append("We offer products for men, women, and kids. You can browse the categories and product listings on the website.")

    if any(keyword in q for keyword in ['white', 'color']):
        answers.append("We have multiple colors available, including white. Please check the product listing for the latest stock.")

    if answers:
        return " ".join(answers[:2])

    return "Please contact us at support@engine.pk"


def _stock_lookup_count(color=None, size=None):
    try:
        stmt = db.select(Products_variants).join(
            Product_inventory,
            Product_inventory.p_variants_id == Products_variants.p_variants_id
        ).where(Product_inventory.stock_quantity > 0)

        if color:
            stmt = stmt.where(Products_variants.color.ilike(f'%{color}%'))
        if size:
            stmt = stmt.where(Products_variants.size.ilike(f'%{size}%'))

        results = db.session.execute(stmt).scalars().all()
        return len(results)
    except RuntimeError:
        return 0


def _catalog_products_for_audience(audience):
    try:
        stmt = db.select(Products).join(Categories, Categories.id == Products.category_id)

        if audience in ['girls', 'kids']:
            stmt = stmt.where(
                or_(
                    Products.gender.ilike('%female%'),
                    Categories.name.ilike('%girls%'),
                    Categories.name.ilike('%kids%'),
                    Categories.name.ilike('%girls%'),
                    Categories.name.ilike('%kids%')
                )
            )
        elif audience == 'women':
            stmt = stmt.where(or_(Products.gender.ilike('%female%'), Categories.name.ilike('%women%')))
        elif audience == 'men':
            stmt = stmt.where(or_(Products.gender.ilike('%male%'), Categories.name.ilike('%men%')))
        else:
            return []

        return db.session.execute(stmt).scalars().all()[:10]
    except RuntimeError:
        return []


def _call_groq(query):
    if client is None:
        return None

    system_prompt = """
    You are a helpful customer service assistant for ENGINE, a Pakistani fashion e-commerce store.
    Answer in plain text only, no JSON, no markdown, max 3 sentences.
    Rules: use the same language as the customer, never invent facts, and if unsure, say: Please contact us at support@engine.pk
    Store facts:
    - Free shipping above PKR 5,000
    - Standard delivery: 3-5 business days
    - We deliver all over Pakistan
    - 30-day return policy
    - Credit/Debit card, COD, Stripe accepted
    - Men, women, and kids categories available
    - Contact: support@engine.pk
    """

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query},
            ],
            max_tokens=120,
        )
        answer = (response.choices[0].message.content or '').strip()
        if answer:
            return answer
    except Exception:
        return None

    return None


def user_query_answer(query):
    if not query or not str(query).strip():
        return "Please contact us at support@engine.pk"

    q = _normalize_text(query)

    if ('size' in q or 'available in' in q or 'available' in q) and 'm' in q:
        m_count = _stock_lookup_count(size='M')
        if m_count > 0:
            return f"Yes, we currently have {m_count} product variant(s) in size M in stock."
        return "I’m sorry, we do not currently have any size M items in stock for the selected product."

    if ('color' in q or 'white' in q) and 'stock' in q:
        white_count = _stock_lookup_count(color='white')
        if white_count > 0:
            return f"Yes, we currently have {white_count} white product variant(s) in stock."
        return "I’m sorry, we do not currently have white items in stock."

    if 'white' in q and ('girl' in q or 'kids' in q or 'top' in q or 'shirt' in q):
        white_count = _stock_lookup_count(color='white')
        if white_count > 0:
            return "Yes, white items are available in our current stock."

    answer = _store_product_answer(query)
    if answer != "Please contact us at support@engine.pk":
        return answer

    ai_answer = _call_groq(query)
    return ai_answer if ai_answer else "Please contact us at support@engine.pk"