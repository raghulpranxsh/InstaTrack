"""
Order Extraction Engine
Uses an LLM (if configured) or Spacy/Regex fallbacks to extract structured order
information from raw social media chat messages.
"""
import os
import re
import json
from dataclasses import dataclass, field
from typing import Optional

try:
    from google import genai
    from google.genai import types
    from pydantic import BaseModel, Field
except ImportError:
    genai = None

try:
    import spacy
    # Load English tokenizer, tagger, parser and NER
    nlp = spacy.load("en_core_web_sm")
except (ImportError, OSError):
    nlp = None


@dataclass
class ExtractedOrder:
    is_order: bool = False
    confidence: float = 0.0
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    quantity: int = 1
    size: Optional[str] = None
    price: float = 0.0
    delivery_address: Optional[str] = None
    notes: Optional[str] = None


if genai:
    class LLMOrder(BaseModel):
        is_order: bool = Field(description="True if the message is indicating an intent to purchase or order a product.")
        confidence: float = Field(description="Confidence score from 0.0 to 1.0 that this is an order.")
        customer_name: Optional[str] = Field(description="The name of the customer if present.")
        product_name: Optional[str] = Field(description="The name of the product being ordered.")
        quantity: int = Field(description="The quantity of the product being ordered. Default to 1.")
        size: Optional[str] = Field(description="The size of the product if specified.")
        price: float = Field(description="The price of the product if specified. Numeric value only. Default to 0.0")
        delivery_address: Optional[str] = Field(description="The delivery address if specified.")
        notes: Optional[str] = Field(description="Any additional notes or requests.")


# ─── Keyword Sets for Fallback ───────────────────────────────────────────────

ORDER_TRIGGERS = [
    r"\border\b", r"\bwant\s+to\s+(buy|order|get|purchase)\b",
    r"\bi\s+(want|need|would\s+like)\b", r"\bcan\s+i\s+(get|have|order)\b",
    r"\bplease\s+(send|deliver|ship)\b", r"\bi'?ll\s+take\b",
    r"\bbook\b", r"\bpurchase\b", r"\binterested\s+in\b",
    r"\badd\s+to\s+(cart|order)\b", r"\bwant\s+\d+\b",
    r"\bkindly\s+(send|deliver)\b",
]

PRICE_PATTERNS = [
    r"(?:rs\.?|inr|₹|usd|\$)\s*(\d[\d,]*(?:\.\d{1,2})?)",
    r"(\d[\d,]*(?:\.\d{1,2})?)\s*(?:rs\.?|inr|₹|usd|\$)",
    r"(?:price|cost|rate|worth|for)\s*[:\-]?\s*(?:rs\.?|₹|inr|\$)?\s*(\d[\d,]*(?:\.\d{1,2})?)",
    r"(\d[\d,]+)\s*(?:rupees?|bucks?)",
]

QUANTITY_PATTERNS = [
    r"\b(\d+)\s*(?:pcs?|pieces?|units?|nos?|numbers?|items?)\b",
    r"\bquantity\s*[:\-]?\s*(\d+)\b",
    r"\bqty\s*[:\-]?\s*(\d+)\b",
    r"\b(\d+)\s*(?:pairs?|sets?|packs?|boxes?)\b",
    r"\bwant\s+(\d+)\b",
    r"\border\s+(\d+)\b",
    r"\bx\s*(\d+)\b",
]

SIZE_PATTERNS = [
    r"\bsize\s*[:\-]?\s*(xs|s|m|l|xl|xxl|xxxl|small|medium|large|extra\s+large)\b",
    r"\b(xs|xxs|s|m|l|xl|xxl|xxxl)\s+size\b",
    r"\bsize\s+(\d{1,3}(?:\.\d)?)\b",   # shoe / waist sizes
    r"\b(\d{1,3}(?:\.\d)?)\s*(?:uk|us|eu|cm|mm|inch|in)\b",
]

NAME_PATTERNS = [
    r"(?:my\s+name\s+is|i'?m|name[:\-])\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
    r"(?:customer|buyer)[:\-]\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
]

ADDRESS_PATTERNS = [
    r"(?:deliver(?:y)?\s+(?:to|address)?|address|ship\s+to|send\s+to)[:\-]?\s*(.{10,120}?)(?:\.|$|\n)",
    r"(?:flat|house|no\.?|plot|door)\s*[#\.]?\s*\w+.{5,80}(?:road|street|avenue|lane|nagar|colony|block|sector)",
    r"\d+[,\s]+[\w\s]+(?:road|street|avenue|lane|nagar|colony|block|sector|district|city|town|village)\b.{0,50}",
    r"(?:pin(?:code)?|postal)[:\s]*(\d{5,6})",
]

PRODUCT_KEYWORDS = [
    "shirt", "tshirt", "t-shirt", "kurti", "saree", "dress", "jeans", "trouser",
    "shoes", "sneakers", "sandals", "bag", "handbag", "wallet", "watch", "earrings",
    "necklace", "ring", "bracelet", "kurta", "salwar", "dupatta", "lehenga",
    "phone case", "cover", "cap", "hat", "jacket", "hoodie", "sweater", "blouse",
    "skirt", "shorts", "leggings", "yoga pants", "material", "cloth", "fabric",
    "gift", "combo", "set", "pack", "bottle", "mug", "frame", "poster",
]

# ─── LLM Extractor ───────────────────────────────────────────────────────────

def extract_with_llm(text: str) -> Optional[ExtractedOrder]:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not genai or not api_key:
        return None
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"Extract order details from this natural language message: '{text}'",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=LLMOrder,
            ),
        )
        data = json.loads(response.text)
        return ExtractedOrder(
            is_order=data.get('is_order', False),
            confidence=data.get('confidence', 0.0),
            customer_name=data.get('customer_name'),
            product_name=data.get('product_name'),
            quantity=data.get('quantity', 1),
            size=data.get('size'),
            price=float(data.get('price', 0.0)),
            delivery_address=data.get('delivery_address'),
            notes=data.get('notes')
        )
    except Exception as e:
        print(f"LLM Extraction failed: {e}")
        return None

# ─── Core Extractor ──────────────────────────────────────────────────────────

def extract_order(text: str) -> ExtractedOrder:
    # 1. Try LLM first if available
    llm_result = extract_with_llm(text)
    if llm_result and llm_result.is_order:
        return llm_result

    # 2. Fallback to Regex & Spacy
    result = ExtractedOrder()
    lower = text.lower()

    # Is-order classification
    trigger_hits = sum(1 for p in ORDER_TRIGGERS if re.search(p, lower))
    product_hits = sum(1 for kw in PRODUCT_KEYWORDS if kw in lower)
    has_price = bool(_first_match(PRICE_PATTERNS, lower))
    has_address = bool(_first_match(ADDRESS_PATTERNS, lower, flags=re.IGNORECASE | re.DOTALL))

    score = (trigger_hits * 0.25) + (product_hits * 0.2) + (has_price * 0.25) + (has_address * 0.2)
    result.confidence = min(round(score, 2), 1.0)
    result.is_order = result.confidence >= 0.2 or trigger_hits >= 1

    if not result.is_order:
        return result

    # Standard Regex Fields
    price_raw = _first_match(PRICE_PATTERNS, lower)
    if price_raw:
        result.price = float(price_raw.replace(",", ""))

    qty_raw = _first_match(QUANTITY_PATTERNS, lower)
    if qty_raw:
        result.quantity = int(qty_raw)

    size_raw = _first_match(SIZE_PATTERNS, lower)
    if size_raw:
        result.size = size_raw.upper().strip()

    for kw in PRODUCT_KEYWORDS:
        if kw in lower:
            match = re.search(re.escape(kw) + r"(?:\s+\w+){0,3}", lower)
            result.product_name = match.group(0).strip().title() if match else kw.title()
            break

    addr_raw = _first_match(ADDRESS_PATTERNS, text, flags=re.IGNORECASE | re.DOTALL)
    if addr_raw:
        result.delivery_address = addr_raw.strip().rstrip(".,")

    name_raw = _first_match(NAME_PATTERNS, text)
    if name_raw:
        result.customer_name = name_raw.strip().title()

    # 3. Enhance with Spacy NLP if fields are missing
    if nlp:
        doc = nlp(text)
        if not result.customer_name:
            persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
            if persons:
                result.customer_name = persons[0]
                
        if result.price == 0.0:
            moneys = [ent.text for ent in doc.ents if ent.label_ == "MONEY"]
            if moneys:
                prices = re.findall(r"[\d\.]+", moneys[0])
                if prices:
                    try:
                        result.price = float(prices[0])
                    except ValueError:
                        pass
                        
        if result.quantity == 1: # Default, see if we find distinct quantities
            quants = [ent.text for ent in doc.ents if ent.label_ == "QUANTITY"]
            if quants:
                nums = re.findall(r"\d+", quants[0])
                if nums:
                    result.quantity = int(nums[0])

    return result


def _first_match(patterns: list, text: str, flags: int = re.IGNORECASE) -> Optional[str]:
    for pattern in patterns:
        m = re.search(pattern, text, flags)
        if m:
            return m.group(1) if m.lastindex else m.group(0)
    return None
