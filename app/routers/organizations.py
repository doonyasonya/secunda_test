from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas
from ..database import get_db
import os

router = APIRouter(prefix="/organizations", tags=["organizations"])


def check_api_key(x_api_key: str = Header(...)):
    """
    Проверка API ключа
    
    Args:
        x_api_key: API ключ из заголовка запроса
        
    Returns:
        str: API ключ если он действителен
        
    Raises:
        HTTPException: Если API ключ недействителен
    """
    if x_api_key != os.getenv("API_KEY", "secret_key"):
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key


@router.get("/", response_model=List[schemas.Organization])
def get_organizations_by_activity(
    activity_id: int,
    include_sub: bool = False,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить организации по виду деятельности
    
    Args:
        activity_id: Идентификатор вида деятельности
        include_sub: Включать ли подчиненные виды деятельности
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Organization]: Список организаций
    """
    return crud.get_organizations_by_activity(db, activity_id, include_sub)


@router.get("/geo", response_model=List[schemas.Organization])
def get_organizations_by_geo(
    lat: float,
    lon: float,
    radius_km: Optional[float] = None,
    min_lat: Optional[float] = None,
    max_lat: Optional[float] = None,
    min_lon: Optional[float] = None,
    max_lon: Optional[float] = None,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить организации по географическим координатам
    
    Args:
        lat: Широта центральной точки
        lon: Долгота центральной точки
        radius_km: Радиус поиска в километрах
        min_lat: Минимальная широта (для прямоугольной области)
        max_lat: Максимальная широта (для прямоугольной области)
        min_lon: Минимальная долгота (для прямоугольной области)
        max_lon: Максимальная долгота (для прямоугольной области)
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Organization]: Список организаций
    """
    return crud.get_organizations_by_geo(
        db, lat, lon, radius_km, min_lat, max_lat, min_lon, max_lon
    )


@router.get("/search", response_model=List[schemas.Organization])
def search_organizations_by_name(
    name: str,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Поиск организаций по названию
    
    Args:
        name: Название организации (частичное совпадение)
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Organization]: Список найденных организаций
    """
    return crud.search_organizations_by_name(db, name)


@router.get("/{org_id}", response_model=schemas.Organization)
def get_organization(
    org_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить организацию по идентификатору
    
    Args:
        org_id: Идентификатор организации
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        Organization: Организация
        
    Raises:
        HTTPException: Если организация не найдена
    """
    org = crud.get_organization(db, org_id)
    if not org:
        raise HTTPException(404, "Organization not found")
    return org