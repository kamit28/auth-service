from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from app.core.database import redis_client
from app.core.rate_limiter import AsyncSlidingWindowRateLimiter
from app.domain.auth.router import router as auth_router

app = FastAPI(title="Identity & Access Management Microservice")
app.include_router(auth_router)

rate_limiter = AsyncSlidingWindowRateLimiter(redis_client)

@app.middleware("http")
async def rate_limiting_middleware(request: Request, call_next):
    if request.url.path == "/healthz":
        return await call_next(request)

    client_ip = request.client.host if request.client else "unknown_source"
    path = request.url.path

    if "/auth/register" in path:
        limit, window, policy_name = 5, 60, "Registration Policy"
    elif "/auth/login" in path:
        limit, window, policy_name = 10, 60, "Login Policy"
    else:
        limit, window, policy_name = 60, 60, "General Policy"

    tracking_key = f"{client_ip}:{path}"
    is_blocked = await rate_limiter.is_rate_limited(tracking_key, max_requests=limit, window_seconds=window)

    if is_blocked:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": "Too Many Requests",
                "detail": f"Rate limit exceeded under '{policy_name}'. Maximum allowable structural threshold is {limit} calls per {window} seconds."
            },
            headers={"Retry-After": str(window)}
        )

    response: Response = await call_next(request)
    return response

@app.get("/healthz", status_code=status.HTTP_200_OK, tags=["Infrastructure"])
async def health_check():
    return {"status": "healthy"}
