from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PARTS_BASE_URL: str = "http://parts-service:8000"
    ORDERS_BASE_URL: str = "http://orders-service:8000"
    RETURNS_BASE_URL: str = "http://returns-service:8000"
    REPAIRS_BASE_URL: str = "http://repairs-service:8000"

    BREAKER_FAIL_MAX: int = 3
    BREAKER_RESET_TIMEOUT: int = 30

settings = Settings()
