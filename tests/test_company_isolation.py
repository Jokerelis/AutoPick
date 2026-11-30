from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Company, Car, Reservation, User
from app.auth import hash_password


def test_company_data_isolation(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "autopick-test-secret-key-for-jwt-testing"
    )

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(engine)

    with Session(engine) as db:
        company1 = Company(name="Vilnius")
        company2 = Company(name="Kaunas")

        db.add_all([company1, company2])
        db.flush()

        car1 = Car(
            company_id=company1.id,
            brand="VW",
            model="Golf",
            category="Economic",
            body_type="Hatchback",
            is_4x4=False,
            base_price=30,
            status="Available"
        )

        car2 = Car(
            company_id=company2.id,
            brand="Toyota",
            model="Yaris",
            category="Economic",
            body_type="Hatchback",
            is_4x4=False,
            base_price=30,
            status="Available"
        )

        users = [
            User(
                company_id=company1.id,
                username="vilnius_admin",
                password_hash=hash_password("admin123"),
                role="ADMIN"
            ),
            User(
                company_id=company1.id,
                username="vilnius_client",
                password_hash=hash_password("client123"),
                role="CLIENT"
            ),
            User(
                company_id=company2.id,
                username="kaunas_client",
                password_hash=hash_password("client123"),
                role="CLIENT"
            )
        ]

        db.add_all([car1, car2])
        db.add_all(users)
        db.flush()

        own_car_id = car1.id
        other_car_id = car2.id

        db.commit()

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:

            def login(username, password):
                response = client.post(
                    "/login",
                    json={
                        "username": username,
                        "password": password
                    }
                )

                assert response.status_code == 200

                token = response.json()["access_token"]

                return {
                    "Authorization": f"Bearer {token}"
                }

            vilnius_headers = login(
                "vilnius_admin", "admin123"
            )

            vilnius_client_headers = login(
                "vilnius_client", "client123"
            )

            kaunas_headers = login(
                "kaunas_client", "client123"
            )

            # Savo imones automobiliai
            response = client.get(
                "/companies/1/cars",
                headers=vilnius_headers
            )

            assert response.status_code == 200
            assert len(response.json()) == 1
            assert response.json()[0]["model"] == "Golf"

            # Svetimos imones automobiliai
            response = client.get(
                "/companies/2/cars",
                headers=vilnius_headers
            )

            assert response.status_code == 403

            # Svetimas automobilis su savo imones ID
            response = client.get(
                f"/companies/1/cars/{other_car_id}",
                headers=vilnius_headers
            )

            assert response.status_code == 404

            # Rezervacijos duomenys
            start = date.today() + timedelta(days=7)
            end = start + timedelta(days=3)

            reservation_data = {
                "car_id": other_car_id,
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
                "driver_age": 30,
                "driving_experience": 5
            }

            # Svetimo automobilio rezervacija
            response = client.post(
                "/companies/1/reservations",
                headers=vilnius_client_headers,
                json=reservation_data
            )

            assert response.status_code == 404

            # Rezervacija svetimoje imoneje
            response = client.post(
                "/companies/2/reservations",
                headers=vilnius_client_headers,
                json=reservation_data
            )

            assert response.status_code == 403

            # Kauno klientas mato savo automobili
            response = client.get(
                "/companies/2/cars",
                headers=kaunas_headers
            )

            assert response.status_code == 200
            assert response.json()[0]["model"] == "Yaris"

            # Automobilio redagavimo duomenys
            car_data = {
                "brand": "VW",
                "model": "Golf",
                "category": "Economic",
                "body_type": "Hatchback",
                "is_4x4": False,
                "base_price": 50,
                "status": "Available"
            }

            # Administratorius negali redaguoti
            # svetimos imones automobilio
            response = client.put(
                f"/companies/1/cars/{other_car_id}",
                headers=vilnius_headers,
                json=car_data
            )

            assert response.status_code == 404

            # Klientas negali redaguoti automobilio
            response = client.put(
                f"/companies/1/cars/{own_car_id}",
                headers=vilnius_client_headers,
                json=car_data
            )

            assert response.status_code == 403

            # Administratorius gali redaguoti savo automobili
            response = client.put(
                f"/companies/1/cars/{own_car_id}",
                headers=vilnius_headers,
                json=car_data
            )

            assert response.status_code == 200
            assert response.json()["base_price"] == 50

            # Uz klausa be autentifikacijos
            response = client.get("/companies/1/cars")

            assert response.status_code == 401

            # Patikriname faktinius DB duomenis
            with Session(engine) as db:
                count = db.scalar(
                    select(func.count(Reservation.id))
                )

                assert count == 0

                own_car = db.get(Car, own_car_id)
                other_car = db.get(Car, other_car_id)

                assert own_car.base_price == 50
                assert other_car.base_price == 30
                assert other_car.model == "Yaris"

    finally:
        app.dependency_overrides.clear()
        engine.dispose()