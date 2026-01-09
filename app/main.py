from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import pybreaker
from .config import settings


app = FastAPI(title="Gateway / BFF")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

breaker = pybreaker.CircuitBreaker(
    fail_max=settings.BREAKER_FAIL_MAX,
    reset_timeout=settings.BREAKER_RESET_TIMEOUT,
)

@app.get("/health")
def health():
    return {"status": "ok"}



@app.get("/ui/parts")
async def ui_list_parts():
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"{settings.PARTS_BASE_URL}/api/parts")
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Parts service unavailable")
    return r.json()

@app.get("/ui/parts/{part_id}")
async def ui_get_part(part_id: int):
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"{settings.PARTS_BASE_URL}/api/parts/{part_id}")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail="Part not found")
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Parts service unavailable")
    return r.json()

@breaker
def _orders_post_sync(payload: dict) -> dict:
    r = httpx.post(f"{settings.ORDERS_BASE_URL}/api/orders", json=payload, timeout=5.0)
    r.raise_for_status()
    return r.json()







@app.post("/ui/checkout")
async def ui_checkout(payload: dict):
    """
    Example payload:
    {"user_id":1,"vehicle_id":2,"part_id":5,"quantity":1}
    """
    try:       
        import asyncio
        data = await asyncio.to_thread(_orders_post_sync, payload)
        return data
    except pybreaker.CircuitBreakerError:       
        raise HTTPException(status_code=503, detail="Checkout temporarily unavailable (circuit open)")
    except httpx.HTTPStatusError as e:       
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except Exception:
        raise HTTPException(status_code=502, detail="Orders service unavailable")

@app.get("/ui/orders")
async def ui_list_orders():
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"{settings.ORDERS_BASE_URL}/api/orders")
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Orders service unavailable")
    return r.json()

@app.get("/ui/orders/{order_id}")
async def ui_get_order(order_id: int):
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"{settings.ORDERS_BASE_URL}/api/orders/{order_id}")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail="Order not found")
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Orders service unavailable")
    return r.json()






@app.post("/ui/returns")
async def ui_create_return(payload: dict):
    """
    Example payload:
    {"order_id": 123, "reason":"Wrong part"}
    """
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.post(f"{settings.RETURNS_BASE_URL}/api/returns", json=payload)
    if r.status_code >= 400:
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return r.json()

@app.get("/ui/returns")
async def ui_list_returns():
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"{settings.RETURNS_BASE_URL}/api/returns")
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Returns service unavailable")
    return r.json()
