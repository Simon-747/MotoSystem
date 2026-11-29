from pathlib import Path
from fastapi.templating import Jinja2Templates

from enums.id_type import IdType
from enums.maintenance_type import MaintenanceType


BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")


templates.env.globals["app_name"] = "MotoSystem"

templates.env.globals.update({
    "IdType": IdType,
    "MaintenanceType": MaintenanceType
})
