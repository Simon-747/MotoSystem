from datetime import date

from sqlmodel import Session, select
from sqlalchemy import func

from models.user import UserID
from models.motorcycle import MotorcycleID
from models.maintenance import MaintenanceID
from models.parts import Parts
from models.bill import BillDB, BillPartDB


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

    labor_total = session.exec(
        select(func.coalesce(func.sum(BillDB.labor_cost), 0))
    ).one()

    parts_total = session.exec(
        select(
            func.coalesce(
                func.sum(BillPartDB.quantity * BillPartDB.unit_price),
                0
            )
        )
    ).one()

    revenue_total = float(labor_total) + float(parts_total)

    # Mantenimientos registrados por mes del año actual
    current_year = date.today().year

    months_labels = [
        "Enero", "Febrero", "Marzo", "Abril",
        "Mayo", "Junio", "Julio", "Agosto",
        "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]

    maintenances_by_month = [0] * 12

    maintenance_dates = session.exec(
        select(MaintenanceID.date)
    ).all()

    for maintenance_date in maintenance_dates:
        try:
            parsed_date = date.fromisoformat(str(maintenance_date)[:10])

            if parsed_date.year == current_year:
                maintenances_by_month[parsed_date.month - 1] += 1

        except (ValueError, TypeError):
            continue

    return {
        "users_count": users_count,
        "motorcycles_count": motorcycles_count,
        "maintenances_count": maintenances_count,
        "parts_count": parts_count,
        "bills_count": bills_count,
        "revenue_total": revenue_total,
        "months_labels": months_labels,
        "maintenances_by_month": maintenances_by_month,
        "current_year": current_year
    }
