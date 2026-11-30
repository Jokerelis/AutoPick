from datetime import date
from pydantic import BaseModel, Field


class ReservationCreate(BaseModel):
    car_id: int = Field(gt=0)
    start_date: date
    end_date: date
    driver_age: int = Field(ge=0)
    driving_experience: float = Field(ge=0)

    preferred_body_type: str | None = None

class LoginRequest(BaseModel):
    username: str
    password: str

class CarCreate(BaseModel):
    brand: str
    model: str
    category: str
    body_type: str
    is_4x4: bool
    base_price: float = Field(gt=0)
    status: str = "Available"

class CompanySettingsUpdate(BaseModel):
    weekend_surcharge: float = Field(ge=0, le=1)