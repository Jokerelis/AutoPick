from datetime import date, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Company, Car, CompanySettings
from app.schemas import ReservationCreate
from app.reservation_service import create_reservation


def test_company_settings():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        company1 = Company(name="Vilnius")
        company2 = Company(name="Kaunas")

        db.add_all([company1, company2])
        db.flush()

        settings1 = CompanySettings(
            company_id=company1.id,
            weekend_surcharge=0.0
        )

        settings2 = CompanySettings(
            company_id=company2.id,
            weekend_surcharge=0.0
        )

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

        db.add_all([settings1, settings2, car1, car2])
        db.commit()

        start = date.today() + timedelta(
            days=(5 - date.today().weekday()) % 7 + 7
        )

        end = start + timedelta(days=2)

        data1 = ReservationCreate(
            car_id=car1.id,
            start_date=start,
            end_date=end,
            driver_age=30,
            driving_experience=5
        )

        data2 = ReservationCreate(
            car_id=car2.id,
            start_date=start,
            end_date=end,
            driver_age=30,
            driving_experience=5
        )

        reservation1 = create_reservation(
            db, company1.id, data1
        )

        reservation2 = create_reservation(
            db, company2.id, data2
        )

        assert reservation1.total_price == 60.0
        assert reservation2.total_price == 60.0

        settings1.weekend_surcharge = 0.15
        db.commit()

        data1.start_date += timedelta(days=7)
        data1.end_date += timedelta(days=7)

        data2.start_date += timedelta(days=7)
        data2.end_date += timedelta(days=7)

        reservation1 = create_reservation(
            db, company1.id, data1
        )

        reservation2 = create_reservation(
            db, company2.id, data2
        )

        assert reservation1.total_price == 69.0
        assert reservation2.total_price == 60.0

    engine.dispose()