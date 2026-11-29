from fastapi import (
    APIRouter,
    HTTPException,
    Response,
    status,
    Depends,
    Request,
    Form
)
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select

from templating import templates

from models.bill import (
    BillCreate,
    BillBase,
    Bill,
    BillUpdateInput,
    BillUpdate,
    BillPart,
    BillDB,
)
from models.user import UserID
from models.maintenance import MaintenanceID
from models.parts import Parts

from data.db.db_connection import get_session

from data.db.operations.bill_operation_db import (
    create_bill_db,
    read_all_bills_db,
    read_one_bill_db,
    update_bill_db,
    delete_bill_db,
)

router = APIRouter()


def validate_bill_relations(
    session: Session,
    user_id: int,
    maintenance_id: int
):
    user = session.get(UserID, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    maintenance = session.get(MaintenanceID, maintenance_id)

    if maintenance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance not found"
        )


# =========================
# RUTAS HTML
# =========================


@router.get("/page")
def bills_page(
    request: Request,
    session: Session = Depends(get_session)
):
    bills_list = read_all_bills_db(session)

    parts_list = session.exec(select(Parts)).all()

    parts_dict = {
        part.id: part
        for part in parts_list
    }

    return templates.TemplateResponse(
        request,
        "bills/bills.html",
        {
            "title": "Facturas",
            "bills": bills_list,
            "parts": parts_dict
        }
    )

@router.get("/new")
def new_bill_page(
    request: Request,
    session: Session = Depends(get_session)
):
    users = session.exec(select(UserID)).all()
    maintenances = session.exec(select(MaintenanceID)).all()

    parts = session.exec(
        select(Parts).where(Parts.is_active == True)
    ).all()

    return templates.TemplateResponse(
        request,
        "bills/new_bill.html",
        {
            "title": "Registrar factura",
            "users": users,
            "maintenances": maintenances,
            "parts": parts
        }
    )


@router.post("/new")
async def create_bill_page(
    request: Request,
    user_id: int = Form(...),
    maintenance_id: int = Form(...),
    date: str = Form(...),
    description: str = Form(...),
    labor_cost: float = Form(...),
    session: Session = Depends(get_session)
):
    form = await request.form()

    user = session.get(UserID, user_id)
    maintenance = session.get(MaintenanceID, maintenance_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="El usuario seleccionado no existe."
        )

    if maintenance is None:
        raise HTTPException(
            status_code=404,
            detail="El mantenimiento seleccionado no existe."
        )

    part_ids = form.getlist("part_ids")
    bill_parts = []

    if not part_ids:
        raise HTTPException(
            status_code=400,
            detail="Debes seleccionar al menos un repuesto."
        )

    for part_id in part_ids:
        part_id = int(part_id)
        quantity = int(form.get(f"quantity_{part_id}", 1))

        part = session.get(Parts, part_id)

        if part is None:
            raise HTTPException(
                status_code=404,
                detail=f"El repuesto con ID {part_id} no existe."
            )

        if not part.is_active:
            raise HTTPException(
                status_code=409,
                detail=f"El repuesto {part.name} está inactivo."
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"La cantidad del repuesto {part.name} debe ser mayor que cero."
            )

        bill_parts.append(
            BillPart(
                part_id=part.id,
                quantity=quantity,
                unit_price=part.price
            )
        )

    new_bill = BillBase(
        user_id=user_id,
        maintenance_id=maintenance_id,
        date=date,
        description=description,
        parts=bill_parts,
        labor_cost=labor_cost
    )

    create_bill_db(session, new_bill)

    return RedirectResponse(
        url="/bills/page",
        status_code=303
    )


@router.get("/{bill_id}/edit")
def edit_bill_page(
    bill_id: int,
    request: Request,
    session: Session = Depends(get_session)
):
    bill = read_one_bill_db(session, bill_id)

    if bill is None:
        return RedirectResponse(
            url="/bills/page",
            status_code=303
        )

    users = session.exec(select(UserID)).all()
    maintenances = session.exec(select(MaintenanceID)).all()

    parts = session.exec(
        select(Parts).where(Parts.is_active == True)
    ).all()

    return templates.TemplateResponse(
        request,
        "bills/edit_bill.html",
        {
            "title": "Editar factura",
            "bill": bill,
            "users": users,
            "maintenances": maintenances,
            "parts": parts
        }
    )


@router.post("/{bill_id}/edit")
async def update_bill_page(
    bill_id: int,
    request: Request,
    user_id: int = Form(...),
    maintenance_id: int = Form(...),
    date: str = Form(...),
    description: str = Form(...),
    labor_cost: float = Form(...),
    session: Session = Depends(get_session)
):
    bill = read_one_bill_db(session, bill_id)

    if bill is None:
        return RedirectResponse(
            url="/bills/page",
            status_code=303
        )

    form = await request.form()

    user = session.get(UserID, user_id)
    maintenance = session.get(MaintenanceID, maintenance_id)

    if user is None or maintenance is None:
        raise HTTPException(
            status_code=404,
            detail="El usuario o mantenimiento seleccionado no existe."
        )

    part_ids = form.getlist("part_ids")

    if not part_ids:
        raise HTTPException(
            status_code=400,
            detail="Debes seleccionar al menos un repuesto."
        )

    bill_parts = []

    for part_id in part_ids:
        part_id = int(part_id)
        quantity = int(form.get(f"quantity_{part_id}", 1))

        part = session.get(Parts, part_id)

        if part is None or not part.is_active:
            raise HTTPException(
                status_code=409,
                detail=f"El repuesto con ID {part_id} no existe o está inactivo."
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"La cantidad del repuesto {part.name} debe ser mayor que cero."
            )

        bill_parts.append(
            BillPart(
                part_id=part.id,
                quantity=quantity,
                unit_price=part.price
            )
        )

    updated_bill = BillUpdate(
        user_id=user_id,
        maintenance_id=maintenance_id,
        date=date,
        description=description,
        parts=bill_parts,
        labor_cost=labor_cost
    )

    update_bill_db(session, bill_id, updated_bill)

    return RedirectResponse(
        url="/bills/page",
        status_code=303
    )


@router.post("/{bill_id}/delete")
def delete_bill_page(
    bill_id: int,
    session: Session = Depends(get_session)
):
    bill = read_one_bill_db(session, bill_id)

    if bill is None:
        return RedirectResponse(
            url="/bills/page",
            status_code=303
        )

    delete_bill_db(session, bill_id)

    return RedirectResponse(
        url="/bills/page",
        status_code=303
    )


# =========================
# RUTAS API
# =========================

@router.post(
    "/",
    response_model=Bill,
    status_code=status.HTTP_201_CREATED
)
def create_bill(
    new_bill: BillCreate,
    session: Session = Depends(get_session)
):
    validate_bill_relations(
        session,
        new_bill.user_id,
        new_bill.maintenance_id
    )

    bill_parts = []

    for bill_part in new_bill.parts:
        part = session.get(Parts, bill_part.part_id)

        if part is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Part with id {bill_part.part_id} not found"
            )

        if not part.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Part with id {bill_part.part_id} is inactive"
            )

        bill_parts.append(
            BillPart(
                part_id=part.id,
                quantity=bill_part.quantity,
                unit_price=part.price
            )
        )

    bill_data = BillBase(
        user_id=new_bill.user_id,
        maintenance_id=new_bill.maintenance_id,
        date=new_bill.date,
        description=new_bill.description,
        parts=bill_parts,
        labor_cost=new_bill.labor_cost
    )

    return create_bill_db(session, bill_data)


@router.get("/", response_model=list[Bill])
def read_all_bills(
    session: Session = Depends(get_session)
):
    return read_all_bills_db(session)


@router.get("/{bill_id}", response_model=Bill)
def read_one_bill(
    bill_id: int,
    session: Session = Depends(get_session)
):
    bill = read_one_bill_db(session, bill_id)

    if bill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )

    return bill


@router.put("/{bill_id}", response_model=Bill)
def update_bill(
    bill_id: int,
    updated_bill: BillUpdateInput,
    session: Session = Depends(get_session)
):
    current_bill = read_one_bill_db(session, bill_id)

    if current_bill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )

    updated_data = current_bill.model_dump(
        exclude={"parts_total", "total"}
    )

    new_data = updated_bill.model_dump(exclude_unset=True)

    if "parts" in new_data and new_data["parts"] is not None:
        bill_parts = []

        for bill_part in new_data["parts"]:
            part = session.get(Parts, bill_part["part_id"])

            if part is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Part with id {bill_part['part_id']} not found"
                )

            if not part.is_active:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Part with id {bill_part['part_id']} is inactive"
                )

            bill_parts.append(
                BillPart(
                    part_id=part.id,
                    quantity=bill_part["quantity"],
                    unit_price=part.price
                )
            )

        new_data["parts"] = bill_parts

    updated_data.update(new_data)

    validate_bill_relations(
        session,
        updated_data["user_id"],
        updated_data["maintenance_id"]
    )

    bill_update = BillUpdate(**updated_data)

    return update_bill_db(session, bill_id, bill_update)


@router.delete(
    "/{bill_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_bill(
    bill_id: int,
    session: Session = Depends(get_session)
):
    deleted = delete_bill_db(session, bill_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
