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

from models.motorcycle import MotorcycleBase, MotorcycleID
from models.user import UserID
from models.maintenance import MaintenanceID

from data.db.db_connection import get_session
from data.db.operations.motorcycle_operation_db import (
    create_motorcycle_db,
    read_all_motorcycles_db,
    read_one_motorcycle_db,
    update_motorcycle_db,
    delete_motorcycle_db
)
from data.db.operations.user_operation_db import (
    read_all_users_db
)

router = APIRouter()


# ==========================
# HTML ROUTES
# ==========================

@router.get("/page")
def motorcycles_page(
    request: Request,
    session: Session = Depends(get_session)
):
    motorcycles = read_all_motorcycles_db(session)
    users = read_all_users_db(session)

    users_dict = {
        user.id: user
        for user in users
    }

    return templates.TemplateResponse(
        request,
        "motorcycles/motorcycles.html",
        {
            "title": "Motocicletas",
            "motorcycles": motorcycles,
            "users": users_dict
        }
    )


@router.get("/new")
def new_motorcycle_page(
    request: Request,
    session: Session = Depends(get_session)
):
    users = read_all_users_db(session)

    return templates.TemplateResponse(
        request,
        "motorcycles/new_motorcycle.html",
        {
            "title": "Registrar motocicleta",
            "users": users
        }
    )


@router.post("/new")
def create_motorcycle_page(
    plate: str = Form(...),
    brand: str = Form(...),
    model: str = Form(...),
    engine_displacement: int = Form(...),
    year: int = Form(...),
    mileage: int = Form(...),
    user_id: int = Form(...),
    session: Session = Depends(get_session)
):
    new_motorcycle = MotorcycleBase(
        plate=plate,
        brand=brand,
        model=model,
        engine_displacement=engine_displacement,
        year=year,
        mileage=mileage,
        user_id=user_id
    )

    create_motorcycle_db(session, new_motorcycle)

    return RedirectResponse(
        url="/motorcycles/page",
        status_code=303
    )


@router.get("/{motorcycle_id}/edit")
def edit_motorcycle_page(
    motorcycle_id: int,
    request: Request,
    session: Session = Depends(get_session)
):
    motorcycle = read_one_motorcycle_db(session, motorcycle_id)

    if motorcycle is None:
        return RedirectResponse(
            url="/motorcycles/page",
            status_code=303
        )

    users = read_all_users_db(session)

    return templates.TemplateResponse(
        request=request,
        name="motorcycles/edit_motorcycle.html",
        context={
            "title": "Editar motocicleta",
            "motorcycle": motorcycle,
            "users": users
        }
    )


@router.post("/{motorcycle_id}/edit")
def update_motorcycle_page(
    motorcycle_id: int,
    plate: str = Form(...),
    brand: str = Form(...),
    model: str = Form(...),
    engine_displacement: int = Form(...),
    year: int = Form(...),
    mileage: int = Form(...),
    user_id: int = Form(...),
    session: Session = Depends(get_session)
):
    updated_motorcycle = MotorcycleBase(
        plate=plate,
        brand=brand,
        model=model,
        engine_displacement=engine_displacement,
        year=year,
        mileage=mileage,
        user_id=user_id
    )

    motorcycle = update_motorcycle_db(
        session,
        motorcycle_id,
        updated_motorcycle
    )

    if motorcycle is None:
        return RedirectResponse(
            url="/motorcycles/page",
            status_code=303
        )

    return RedirectResponse(
        url="/motorcycles/page",
        status_code=303
    )


@router.post("/{motorcycle_id}/delete")
def delete_motorcycle_page(
    motorcycle_id: int,
    session: Session = Depends(get_session)
):
    motorcycle = read_one_motorcycle_db(session, motorcycle_id)

    if motorcycle is None:
        return RedirectResponse(
            url="/motorcycles/page",
            status_code=303
        )

    statement = select(MaintenanceID).where(
        MaintenanceID.motorcycle_id == motorcycle_id
    )

    maintenances = session.exec(statement).all()

    if maintenances:
        return RedirectResponse(
            url="/motorcycles/page?error=maintenance",
            status_code=303
        )

    delete_motorcycle_db(session, motorcycle_id)

    return RedirectResponse(
        url="/motorcycles/page",
        status_code=303
    )


# ==========================
# API ROUTES
# ==========================

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=MotorcycleID
)
def create_motorcycle(
    new_motorcycle: MotorcycleBase,
    session: Session = Depends(get_session)
):
    owner = session.get(UserID, new_motorcycle.user_id)

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )

    return create_motorcycle_db(session, new_motorcycle)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[MotorcycleID]
)
def show_motorcycles(session: Session = Depends(get_session)):
    motorcycles = read_all_motorcycles_db(session)

    if not motorcycles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No motorcycles found"
        )

    return motorcycles


@router.get(
    "/{motorcycle_id}",
    status_code=status.HTTP_200_OK,
    response_model=MotorcycleID
)
def get_motorcycle(
    motorcycle_id: int,
    session: Session = Depends(get_session)
):
    motorcycle = read_one_motorcycle_db(session, motorcycle_id)

    if motorcycle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Motorcycle not found"
        )

    return motorcycle


@router.put(
    "/{motorcycle_id}",
    status_code=status.HTTP_200_OK,
    response_model=MotorcycleID
)
def update_motorcycle(
    motorcycle_id: int,
    updated_motorcycle: MotorcycleBase,
    session: Session = Depends(get_session)
):
    owner = session.get(UserID, updated_motorcycle.user_id)

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )

    motorcycle = update_motorcycle_db(
        session,
        motorcycle_id,
        updated_motorcycle
    )

    if motorcycle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Motorcycle not found"
        )

    return motorcycle


@router.delete(
    "/{motorcycle_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_motorcycle(
    motorcycle_id: int,
    session: Session = Depends(get_session)
):
    motorcycle = read_one_motorcycle_db(session, motorcycle_id)

    if motorcycle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Motorcycle not found"
        )

    maintenance_statement = select(MaintenanceID).where(
        MaintenanceID.motorcycle_id == motorcycle_id
    )
    maintenances = session.exec(maintenance_statement).first()

    if maintenances is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete motorcycle with registered maintenances"
        )

    delete_motorcycle_db(session, motorcycle_id)
