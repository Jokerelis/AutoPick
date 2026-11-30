from sqlalchemy import select

from .models import CompanySettings


def get_weekend_surcharge(db, company_id):
    settings = db.scalar(
        select(CompanySettings).where(
            CompanySettings.company_id == company_id
        )
    )

    if settings is None:
        return 0.0

    return settings.weekend_surcharge