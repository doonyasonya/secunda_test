from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas
from ..database import get_db
import os

router = APIRouter(prefix="/activities", tags=["activities"])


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


@router.get("/", response_model=List[schemas.Activity])
def get_activities(
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Получить все виды деятельности
    
    Args:
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        List[Activity]: Список всех видов деятельности
    """
    return crud.get_activities(db)


@router.post("/", response_model=schemas.Activity)
def create_activity(
    activity: schemas.ActivityBase,
    db: Session = Depends(get_db),
    api_key: str = Depends(check_api_key)
):
    """
    Создать новый вид деятельности
    
    Args:
        activity: Данные нового вида деятельности
        db: Сессия базы данных
        api_key: API ключ
        
    Returns:
        Activity: Созданный вид деятельности
        
    Raises:
        HTTPException: Если превышен максимальный уровень вложенности
    """
    try:
        return crud.create_activity(db, activity)
    except ValueError as e:
        raise HTTPException(400, str(e))