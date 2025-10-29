from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas
from ..database import get_db
import os

router = APIRouter(prefix="/buildings", tags=["buildings"])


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


@router.get("/", response_model=List[schemas.Building])
def get_buildings(
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить все здания
    
    Args:
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Building]: Список всех зданий
    """
    return crud.get_buildings(db)


@router.get(
    "/{building_id}/organizations",
    response_model=List[schemas.Organization]
)
def get_organizations_in_building(
    building_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить организации в здании
    
    Args:
        building_id: Идентификатор здания
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Organization]: Список организаций в здании
    """
    return crud.get_organizations_in_building(db, building_id)