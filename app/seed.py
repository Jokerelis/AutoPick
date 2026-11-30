from .database import Base, engine, SessionLocal
from .models import Company, Car, Reservation, User, CompanySettings
from .auth import hash_password
from sqlalchemy import inspect

def seed_database():
    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        columns = inspect(connection).get_columns(
            "reservations"
        )

        if not any(
                column["name"] == "user_id"
                for column in columns
        ):
            connection.exec_driver_sql(
                "ALTER TABLE reservations "
                "ADD COLUMN user_id INTEGER REFERENCES users(id)"
            )
    with SessionLocal() as db:

        company1 = db.query(Company).filter_by(
            name="AutoPick Vilnius"
        ).first()

        company2 = db.query(Company).filter_by(
            name="AutoPick Kaunas"
        ).first()

        if company1 is None:
            company1 = Company(name="AutoPick Vilnius")
            db.add(company1)

        if company2 is None:
            company2 = Company(name="AutoPick Kaunas")
            db.add(company2)

        db.flush()

        if not db.query(Car).first():

            cars = [
                Car(
                    company_id=company1.id,
                    brand="Volkswagen",
                    model="Golf",
                    category="Economic",
                    body_type="Hatchback",
                    is_4x4=False,
                    base_price=30.0
                ),
                Car(
                    company_id=company1.id,
                    brand="Audi",
                    model="A6",
                    category="Comfort",
                    body_type="Sedan",
                    is_4x4=False,
                    base_price=45.0
                ),
                Car(
                    company_id=company1.id,
                    brand="Mazda",
                    model="MX-5",
                    category="Sport",
                    body_type="Convertible",
                    is_4x4=False,
                    base_price=55.0
                ),
                Car(
                    company_id=company1.id,
                    brand="BMW",
                    model="X5",
                    category="Premium",
                    body_type="SUV",
                    is_4x4=True,
                    base_price=90.0
                ),
                Car(
                    company_id=company2.id,
                    brand="Toyota",
                    model="Yaris",
                    category="Economic",
                    body_type="Hatchback",
                    is_4x4=False,
                    base_price=30.0
                ),
                Car(
                    company_id=company2.id,
                    brand="BMW",
                    model="320",
                    category="Comfort",
                    body_type="Sedan",
                    is_4x4=False,
                    base_price=55.0
                ),
                Car(
                    company_id=company2.id,
                    brand="Subaru",
                    model="Forester",
                    category="Economic",
                    body_type="SUV",
                    is_4x4=True,
                    base_price=45.0
                ),
                Car(
                    company_id=company2.id,
                    brand="BMW",
                    model="M4",
                    category="Sport",
                    body_type="Coupe",
                    is_4x4=False,
                    base_price=110.0
                ),
                Car(
                    company_id=company2.id,
                    brand="Audi",
                    model="A6",
                    category="Economic",
                    body_type="Sedan",
                    is_4x4=False,
                    base_price=38.0
                )
            ]

            db.add_all(cars)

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
                username="kaunas_admin",
                password_hash=hash_password("admin123"),
                role="ADMIN"
            ),
            User(
                company_id=company2.id,
                username="kaunas_client",
                password_hash=hash_password("client123"),
                role="CLIENT"
            )
        ]

        for user in users:
            existing_user = db.query(User).filter_by(
                username=user.username
            ).first()

            if existing_user is None:
                db.add(user)

        for company in [company1, company2]:
            settings = db.query(CompanySettings).filter_by(
                company_id=company.id
            ).first()

            if settings is None:
                db.add(
                    CompanySettings(
                        company_id=company.id,
                        weekend_surcharge=0.0
                    )
                )
        db.commit()

        print("Duomenu baze sekmingai paruosta!")


if __name__ == "__main__":
    seed_database()