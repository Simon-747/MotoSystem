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
from sqlalchemy import func, or_

from templating import templates

from models.parts import PartsBase, Parts, PartsUpdate

from data.db.db_connection import get_session

from data.db.operations.parts_operation_db import (
    create_parts_db,
    read_all_parts_db,
    read_one_parts_db,
    update_parts_db,
    delete_parts_db,
    delete_parts_permanently_db
)

router = APIRouter()


# =========================
# RUTAS HTML
# =========================

@router.get("/page")
def parts_page(
    request: Request,
    session: Session = Depends(get_session)
):
    parts_list = read_all_parts_db(session)

    return templates.TemplateResponse(
        request,
        "parts/parts.html",
        {
            "title": "Repuestos",
            "parts": parts_list
        }
    )


@router.get("/new")
def new_parts_page(request: Request):
    return templates.TemplateResponse(
        request,
        "parts/new_parts.html",
        {
            "title": "Registrar repuesto"
        }
    )


@router.post("/new")
def create_parts_page(
    name: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    brand: str = Form(...),
    compatible_brands: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    session: Session = Depends(get_session)
):
    compatible_brands_list = [
        item.strip()
        for item in compatible_brands.split(",")
        if item.strip()
    ]

    new_parts = PartsBase(
        name=name,
        description=description,
        category=category,
        brand=brand,
        compatible_brands=compatible_brands_list,
        price=price,
        stock=stock
    )

    create_parts_db(session, new_parts)

    return RedirectResponse(
        url="/parts/page",
        status_code=303
    )


@router.get("/{parts_id}/edit")
def edit_parts_page(
    parts_id: int,
    request: Request,
    session: Session = Depends(get_session)
):
    parts = read_one_parts_db(session, parts_id)

    if parts is None:
        return RedirectResponse(
            url="/parts/page",
            status_code=303
        )

    return templates.TemplateResponse(
        request,
        "parts/edit_parts.html",
        {
            "title": "Editar repuesto",
            "parts": parts
        }
    )


@router.post("/{parts_id}/edit")
def update_parts_page(
    parts_id: int,
    name: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    brand: str = Form(...),
    compatible_brands: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    session: Session = Depends(get_session)
):
    compatible_brands_list = [
        item.strip()
        for item in compatible_brands.split(",")
        if item.strip()
    ]

    updated_parts = PartsUpdate(
        name=name,
        description=description,
        category=category,
        brand=brand,
        compatible_brands=compatible_brands_list,
        price=price,
        stock=stock
    )

    parts = update_parts_db(
        session,
        parts_id,
        updated_parts
    )

    if parts is None:
        return RedirectResponse(
            url="/parts/page",
            status_code=303
        )

    return RedirectResponse(
        url="/parts/page",
        status_code=303
    )


@router.post("/{parts_id}/delete")
def delete_parts_page(
    parts_id: int,
    session: Session = Depends(get_session)
):
    parts = read_one_parts_db(session, parts_id)

    if parts is None or not parts.is_active:
        return RedirectResponse(
            url="/parts/page",
            status_code=303
        )

    delete_parts_db(session, parts_id)

    return RedirectResponse(
        url="/parts/page",
        status_code=303
    )


@router.post("/{parts_id}/delete-permanently")
def delete_parts_permanently_page(
    parts_id: int,
    session: Session = Depends(get_session)
):
    parts = read_one_parts_db(session, parts_id)

    if parts is None:
        return RedirectResponse(
            url="/parts/page",
            status_code=303
        )

    result = delete_parts_permanently_db(
        session,
        parts_id
    )

    if result is False:
        return RedirectResponse(
            url="/parts/page?error=used_in_bill",
            status_code=303
        )

    return RedirectResponse(
        url="/parts/page",
        status_code=303
    )


# =========================
# RUTAS API
# =========================

@router.post(
    "/",
    response_model=Parts,
    status_code=status.HTTP_201_CREATED
)
def create_parts(
    parts: PartsBase,
    session: Session = Depends(get_session)
):
    return create_parts_db(session, parts)


@router.get("/", response_model=list[Parts])
def read_parts(
    search: str | None = None,
    category: str | None = None,
    is_active: bool | None = None,
    session: Session = Depends(get_session)
):
    statement = select(Parts)

    if search is not None:
        search_term = search.lower()

        statement = statement.where(
            or_(
                func.lower(Parts.name).contains(search_term),
                func.lower(Parts.brand).contains(search_term)
            )
        )

    if category is not None:
        statement = statement.where(
            func.lower(Parts.category) == category.lower()
        )

    if is_active is not None:
        statement = statement.where(
            Parts.is_active == is_active
        )

    parts_list = session.exec(statement).all()

    return parts_list


@router.get("/{parts_id}", response_model=Parts)
def read_part(
    parts_id: int,
    session: Session = Depends(get_session)
):
    parts = read_one_parts_db(session, parts_id)

    if parts is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Part not found"
        )

    return parts


@router.put("/{parts_id}", response_model=Parts)
def update_parts(
    parts_id: int,
    updated_parts: PartsUpdate,
    session: Session = Depends(get_session)
):
    parts = update_parts_db(
        session,
        parts_id,
        updated_parts
    )

    if parts is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Part not found"
        )

    return parts


@router.delete("/{parts_id}")
def delete_parts(
    parts_id: int,
    session: Session = Depends(get_session)
):
    deleted = delete_parts_db(session, parts_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Part not found"
        )

    return {
        "message": "Part deleted successfully"
    }
