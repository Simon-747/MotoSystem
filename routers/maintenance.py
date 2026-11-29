from fastapi import (
    APIRouter,
    HTTPException,
    status,
    Depends,
    Request,
    Form
)
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select

from templating import templates

from enums.maintenance_type import MaintenanceType

from models.maintenance import MaintenanceBase, MaintenanceID
from models.motorcycle import MotorcycleID
from models.bill import BillDB

from data.db.db_connection import get_session

from data.db.operations.maintenance_operation_db import (
    create_maintenance_db,
    read_all_maintenances_db,
    read_one_maintenance_db,
    update_maintenance_db,
    delete_maintenance_db
)

from data.db.operations.motorcycle_operation_db import (
    read_all_motorcycles_db
)


router = APIRouter()


# =========================
# RUTAS HTML
# =========================

@router.get("/page")
def maintenances_page(
    request: Request,
    session: Session = Depends(get_session)
):
    maintenances = read_all_maintenances_db(session)
    motorcycles = read_all_motorcycles_db(session)

    motorcycles_dict = {
        motorcycle.id: motorcycle
        for motorcycle in motorcycles
    }

    return templates.TemplateResponse(
        request,
        "maintenances/maintenances.html",
        {
            "title": "Mantenimientos",
            "maintenances": maintenances,
            "motorcycles": motorcycles_dict
        }
    )


@router.get("/new")
def new_maintenance_page(
    request: Request,
    session: Session = Depends(get_session)
):
    motorcycles = read_all_motorcycles_db(session)

    return templates.TemplateResponse(
        request,
        "maintenances/new_maintenance.html",
        {
            "title": "Registrar mantenimiento",
            "motorcycles": motorcycles,
            "MaintenanceType": MaintenanceType
        }
    )


@router.post("/new")
def create_maintenance_page(
    motorcycle_id: int = Form(...),
    maintenance_type: MaintenanceType = Form(...),
    date: str = Form(...),
    mileage: int = Form(...),
    description: str = Form(...),
    cost: float = Form(...),
    session: Session = Depends(get_session)
):
    new_maintenance = MaintenanceBase(
        motorcycle_id=motorcycle_id,
        maintenance_type=maintenance_type,
        date=date,
        mileage=mileage,
        description=description,
        cost=cost
    )

    create_maintenance_db(session, new_maintenance)

    return RedirectResponse(
        url="/maintenances/page",
        status_code=303
    )


@router.get("/{maintenance_id}/edit")
def edit_maintenance_page(
    maintenance_id: int,
    request: Request,
    session: Session = Depends(get_session)
):
    maintenance = read_one_maintenance_db(
        session,
        maintenance_id
    )

    if maintenance is None:
        return RedirectResponse(
            url="/maintenances/page",
            status_code=303
        )

    motorcycles = read_all_motorcycles_db(session)

    return templates.TemplateResponse(
        request=request,
        name="maintenances/edit_maintenance.html",
        context={
            "title": "Editar mantenimiento",
            "maintenance": maintenance,
            "motorcycles": motorcycles,
            "MaintenanceType": MaintenanceType
        }
    )


@router.post("/{maintenance_id}/edit")
def update_maintenance_page(
    maintenance_id: int,
    motorcycle_id: int = Form(...),
    maintenance_type: MaintenanceType = Form(...),
    date: str = Form(...),
    mileage: int = Form(...),
    description: str = Form(...),
    cost: float = Form(...),
    session: Session = Depends(get_session)
):
    updated_maintenance = MaintenanceBase(
        motorcycle_id=motorcycle_id,
        maintenance_type=maintenance_type,
        date=date,
        mileage=mileage,
        description=description,
        cost=cost
    )

    maintenance = update_maintenance_db(
        session,
        maintenance_id,
        updated_maintenance
    )

    if maintenance is None:
        return RedirectResponse(
            url="/maintenances/page",
            status_code=303
        )

    return RedirectResponse(
        url="/maintenances/page",
        status_code=303
    )


@router.post("/{maintenance_id}/delete")
def delete_maintenance_page(
    maintenance_id: int,
    session: Session = Depends(get_session)
):
    maintenance = read_one_maintenance_db(
        session,
        maintenance_id
    )

    if maintenance is None:
        return RedirectResponse(
            url="/maintenances/page",
            status_code=303
        )

    statement = select(BillDB).where(
        BillDB.maintenance_id == maintenance_id
    )
    bills = session.exec(statement).all()

    if bills:
        return RedirectResponse(
            url="/maintenances/page?error=bill",
            status_code=303
        )

    delete_maintenance_db(session, maintenance_id)

    return RedirectResponse(
        url="/maintenances/page",
        status_code=303
    )


# =========================
# RUTAS API
# =========================

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=MaintenanceID
)
def create_maintenance(
    new_maintenance: MaintenanceBase,
    session: Session = Depends(get_session)
):
    motorcycle = session.get(
        MotorcycleID,
        new_maintenance.motorcycle_id
    )

    if motorcycle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Motorcycle not found"
        )

    return create_maintenance_db(session, new_maintenance)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[MaintenanceID]
)
def show_maintenances(
    session: Session = Depends(get_session)
):
    maintenances = read_all_maintenances_db(session)

    if not maintenances:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No maintenances found"
        )

    return maintenances


@router.get(
    "/{maintenance_id}",
    status_code=status.HTTP_200_OK,
    response_model=MaintenanceID
)
def get_maintenance(
    maintenance_id: int,
    session: Session = Depends(get_session)
):
    maintenance = read_one_maintenance_db(
        session,
        maintenance_id
    )

    if maintenance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance not found"
        )

    return maintenance


@router.put(
    "/{maintenance_id}",
    status_code=status.HTTP_200_OK,
    response_model=MaintenanceID
)
def update_maintenance(
    maintenance_id: int,
    updated_maintenance: MaintenanceBase,
    session: Session = Depends(get_session)
):
    motorcycle = session.get(
        MotorcycleID,
        updated_maintenance.motorcycle_id
    )

    if motorcycle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Motorcycle not found"
        )

    maintenance = update_maintenance_db(
        session,
        maintenance_id,
        updated_maintenance
    )

    if maintenance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance not found"
        )

    return maintenance


@router.delete(
    "/{maintenance_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_maintenance(
    maintenance_id: int,
    session: Session = Depends(get_session)
):
    maintenance = read_one_maintenance_db(
        session,
        maintenance_id
    )

    if maintenance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance not found"
        )

    bill_statement = select(BillDB).where(
        BillDB.maintenance_id == maintenance_id
    )
    bills = session.exec(bill_statement).first()

    if bills is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete maintenance with registered bills"
        )

    delete_maintenance_db(session, maintenance_id)
