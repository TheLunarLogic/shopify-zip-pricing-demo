# ZIP Pricing API — FastAPI Backend

A lightweight FastAPI service that returns location-specific product prices based on US ZIP codes.

## Quick Start

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS / Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload --port 8000
```

The API is now live at **http://localhost:8000**.

## API Reference

### `GET /`
Health check.

### `POST /price`
Returns a ZIP-based price estimate.

**Request body:**
```json
{
  "product_id": "12345",
  "zip_code": "75028"
}
```

**Response:**
```json
{
  "price": 1499,
  "zip_code": "75028",
  "product_id": "12345"
}
```

### Hardcoded Pricing

| ZIP Code | Price  |
|----------|--------|
| 75028    | $1,499 |
| 10001    | $1,699 |
| 90210    | $1,799 |
| _other_  | $1,599 |

## Interactive Docs

Once running, open **http://localhost:8000/docs** for the Swagger UI.

## Deploy to Render

| Setting       | Value                                           |
|---------------|------------------------------------------------|
| Build command | `pip install -r requirements.txt`              |
| Start command | `uvicorn main:app --host 0.0.0.0 --port $PORT`|
| Environment   | Python 3                                       |
