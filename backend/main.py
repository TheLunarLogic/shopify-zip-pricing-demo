"""
ZIP-Based Pricing API — FastAPI Backend
========================================
Receives a product ID and ZIP code, returns a location-specific price.

Run locally:
    uvicorn main:app --reload --port 8000

Deploy to Render:
    Build command:  pip install -r requirements.txt
    Start command:  uvicorn main:app --host 0.0.0.0 --port $PORT
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import logging

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Hardcoded ZIP → price lookup (extend as needed)
ZIP_PRICING_RULES: dict[str, int] = {
    "75028": 1499,
    "10001": 1699,
    "90210": 1799,
}

DEFAULT_PRICE: int = 1599  # fallback for unknown ZIPs

# ---------------------------------------------------------------------------
# App Setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="ZIP Pricing API",
    description="Returns location-specific product prices based on ZIP code.",
    version="1.0.0",
)

# CORS — allow Shopify storefronts (and localhost during dev) to call us
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your Shopify domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class PriceRequest(BaseModel):
    """Incoming request from the Shopify storefront."""
    product_id: str = Field(..., min_length=1, description="Shopify product ID")
    zip_code: str = Field(..., min_length=5, max_length=10, description="US ZIP code")


class PriceResponse(BaseModel):
    """Price response sent back to the storefront."""
    price: int = Field(..., description="Estimated price in whole dollars")
    zip_code: str = Field(..., description="ZIP code used for lookup")
    product_id: str = Field(..., description="Shopify product ID")


class ErrorResponse(BaseModel):
    """Standard error envelope."""
    detail: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/", tags=["Health"])
async def health_check():
    """Simple health-check / readiness probe."""
    return {"status": "ok", "service": "zip-pricing-api"}


@app.post(
    "/price",
    response_model=PriceResponse,
    responses={400: {"model": ErrorResponse}},
    tags=["Pricing"],
)
async def get_price(payload: PriceRequest):
    """
    Return a location-specific price for a product.

    Pricing rules are keyed by ZIP code.  Unknown ZIPs receive the
    default price ($1 599).
    """
    zip_code = payload.zip_code.strip()

    if not zip_code.isdigit():
        raise HTTPException(status_code=400, detail="ZIP code must contain only digits.")

    price = ZIP_PRICING_RULES.get(zip_code, DEFAULT_PRICE)

    logger.info(
        "Price lookup — product=%s  zip=%s  price=$%s",
        payload.product_id,
        zip_code,
        price,
    )

    return PriceResponse(
        price=price,
        zip_code=zip_code,
        product_id=payload.product_id,
    )
