from sqlmodel import Session, select
from sqlalchemy import func

from models.user import UserID
from models.motorcycle import MotorcycleID
from models.maintenance import MaintenanceID
from models.parts import Parts
from models.bill import BillDB


def read_dashboard_stats_db(session: Session):

    users_count = session.exec(
        select(func.count()).select_from(UserID)
    ).one()

    motorcycles_count = session.exec(
        select(func.count()).select_from(MotorcycleID)
    ).one()

    maintenances_count = session.exec(
        select(func.count()).select_from(MaintenanceID)
    ).one()

    parts_count = session.exec(
        select(func.count()).select_from(Parts)
    ).one()

    bills_count = session.exec(
        select(func.count()).select_from(BillDB)
    ).one()

    return {
        "users_count": users_count,
        "motorcycles_count": motorcycles_count,
        "maintenances_count": maintenances_count,
        "parts_count": parts_count,
        "bills_count": bills_count
    }