
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Car, User
from .schemas import CarCreate
from .auth import require_admin
from .database import SessionLocal
from .schemas import ReservationCreate
from .auth import get_company_id, check_company_access
from .database import get_db
from .schemas import ReservationCreate, LoginRequest
from .models import Car, User, Reservation
from .models import CompanySettings
from .schemas import CompanySettingsUpdate
from .auth import get_current_user
from .auth import (
    get_company_id,
    check_company_access,
    authenticate_user,
    create_access_token
)

from .reservation_service import (
    create_reservation,
    CarNotFoundError,
    ReservationConflictError
)

app = FastAPI(title="AutoPick API")




def car_to_dict(car):
    return {
        "id": car.id,
        "company_id": car.company_id,
        "brand": car.brand,
        "model": car.model,
        "category": car.category,
        "body_type": car.body_type,
        "is_4x4": car.is_4x4,
        "base_price": car.base_price,
        "status": car.status
    }

def reservation_to_dict(reservation, car, user):
    return {
        "id": reservation.id,
        "company_id": reservation.company_id,
        "car_id": reservation.car_id,
        "user_id": reservation.user_id,
        "username": user.username if user else None,
        "brand": car.brand,
        "model": car.model,
        "start_date": reservation.start_date,
        "end_date": reservation.end_date,
        "driver_age": reservation.driver_age,
        "driving_experience": reservation.driving_experience,
        "total_price": reservation.total_price,
        "status": reservation.status
    }


@app.get("/")
def home():
    return {"message": "AutoPick API is running!"}

@app.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = authenticate_user(
        db,
        data.username,
        data.password
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "username": user.username,
        "company_id": user.company_id,
        "role": user.role
    }

@app.get("/companies/{company_id}/cars")
def get_cars(
    company_id: int,
    authenticated_company_id: int = Depends(get_company_id),
    db: Session = Depends(get_db)
):
    check_company_access(
        company_id, authenticated_company_id
    )

    cars = db.scalars(
        select(Car).where(
            Car.company_id == authenticated_company_id
        )
    ).all()

    return [car_to_dict(car) for car in cars]


@app.get("/companies/{company_id}/cars/{car_id}")
def get_car(
    company_id: int,
    car_id: int,
    authenticated_company_id: int = Depends(get_company_id),
    db: Session = Depends(get_db)
):
    check_company_access(
        company_id, authenticated_company_id
    )

    car = db.scalar(
        select(Car).where(
            Car.id == car_id,
            Car.company_id == authenticated_company_id
        )
    )

    if car is None:
        raise HTTPException(
            status_code=404,
            detail="Car not found"
        )

    return car_to_dict(car)


@app.post("/companies/{company_id}/reservations", status_code=201)
def reserve_car(
    company_id: int,
    data: ReservationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, user.company_id)

    try:
        reservation = create_reservation(
            db,
            user.company_id,
            data,
            user_id=user.id
        )

    except CarNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ReservationConflictError as error:
        raise HTTPException(
            status_code=409,
            detail={
                "message": str(error),
                "alternatives": error.alternatives,
                "recommendation_source": error.recommendation_source
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return {
        "id": reservation.id,
        "company_id": reservation.company_id,
        "car_id": reservation.car_id,
        "user_id": reservation.user_id,
        "total_price": reservation.total_price,
        "status": reservation.status
    }

@app.post("/companies/{company_id}/cars", status_code=201)
def create_car(
    company_id: int,
    data: CarCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(
        company_id, admin.company_id
    )

    car = Car(
        company_id=admin.company_id,
        brand=data.brand,
        model=data.model,
        category=data.category,
        body_type=data.body_type,
        is_4x4=data.is_4x4,
        base_price=data.base_price,
        status=data.status
    )

    db.add(car)
    db.commit()
    db.refresh(car)

    return car_to_dict(car)

@app.put("/companies/{company_id}/cars/{car_id}")
def update_car(
    company_id: int,
    car_id: int,
    data: CarCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, admin.company_id)

    car = db.scalar(
        select(Car).where(
            Car.id == car_id,
            Car.company_id == admin.company_id
        )
    )

    if car is None:
        raise HTTPException(
            status_code=404,
            detail="Car not found"
        )

    car.brand = data.brand
    car.model = data.model
    car.category = data.category
    car.body_type = data.body_type
    car.is_4x4 = data.is_4x4
    car.base_price = data.base_price
    car.status = data.status

    db.commit()
    db.refresh(car)

    return car_to_dict(car)

@app.delete("/companies/{company_id}/cars/{car_id}")
def delete_car(
    company_id: int,
    car_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, admin.company_id)

    car = db.scalar(
        select(Car).where(
            Car.id == car_id,
            Car.company_id == admin.company_id
        )
    )

    if car is None:
        raise HTTPException(
            status_code=404,
            detail="Car not found"
        )

    reservation = db.scalar(
        select(Reservation).where(
            Reservation.car_id == car.id
        ).limit(1)
    )

    if reservation is not None:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete car with existing reservations"
        )

    db.delete(car)
    db.commit()

    return {"message": "Car deleted successfully"}

@app.get("/companies/{company_id}/settings")
def get_company_settings(
    company_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, admin.company_id)

    settings = db.scalar(
        select(CompanySettings).where(
            CompanySettings.company_id == admin.company_id
        )
    )

    if settings is None:
        raise HTTPException(
            status_code=404,
            detail="Company settings not found"
        )

    return {
        "company_id": settings.company_id,
        "weekend_surcharge": settings.weekend_surcharge
    }

@app.put("/companies/{company_id}/settings")
def update_company_settings(
    company_id: int,
    data: CompanySettingsUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, admin.company_id)

    settings = db.scalar(
        select(CompanySettings).where(
            CompanySettings.company_id == admin.company_id
        )
    )

    if settings is None:
        raise HTTPException(
            status_code=404,
            detail="Company settings not found"
        )

    settings.weekend_surcharge = data.weekend_surcharge

    db.commit()
    db.refresh(settings)

    return {
        "company_id": settings.company_id,
        "weekend_surcharge": settings.weekend_surcharge
    }

@app.get("/companies/{company_id}/reservations/my")
def get_my_reservations(
    company_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, user.company_id)

    reservations = db.execute(
        select(Reservation, Car)
        .join(Car, Reservation.car_id == Car.id)
        .where(
            Reservation.company_id == user.company_id,
            Reservation.user_id == user.id,
            Car.company_id == user.company_id
        )
        .order_by(Reservation.start_date.desc())
    ).all()

    return [
        reservation_to_dict(reservation, car, user)
        for reservation, car in reservations
    ]

@app.get("/companies/{company_id}/reservations")
def get_company_reservations(
    company_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, admin.company_id)

    reservations = db.execute(
        select(Reservation, Car, User)
        .join(Car, Reservation.car_id == Car.id)
        .outerjoin(
            User,
            (Reservation.user_id == User.id)
            & (User.company_id == admin.company_id)
        )
        .where(
            Reservation.company_id == admin.company_id,
            Car.company_id == admin.company_id
        )
        .order_by(Reservation.start_date.desc())
    ).all()

    return [
        reservation_to_dict(reservation, car, user)
        for reservation, car, user in reservations
    ]

@app.delete("/companies/{company_id}/reservations/{reservation_id}")
def delete_reservation(
    company_id: int,
    reservation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_company_access(company_id, user.company_id)

    query = select(Reservation).where(
        Reservation.id == reservation_id,
        Reservation.company_id == user.company_id
    )

    if user.role != "ADMIN":
        query = query.where(
            Reservation.user_id == user.id
        )

    reservation = db.scalar(query)

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reservation not found"
        )

    db.delete(reservation)
    db.commit()

    return {
        "message": "Reservation deleted successfully"
    }