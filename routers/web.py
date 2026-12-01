from fastapi import APIRouter, Request, Depends
from sqlmodel import Session

from data.db.db_connection import get_session
from data.db.operations.dashboard_operation import read_dashboard_stats_db

from templating import templates


router = APIRouter()


@router.get("/")
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"title": "Inicio"}
    )

@router.get("/dashboard")
def dashboard(
    request: Request,
    session: Session = Depends(get_session)
):
    stats = read_dashboard_stats_db(session)

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "title": "Dashboard",
            "stats": stats
        }
    )