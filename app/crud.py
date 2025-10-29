from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from . import models, schemas
from typing import List, Optional


def get_activity_level(
    db: Session, 
    activity_id: int, 
    current_level: int = 0
) -> int:
    """
    Получить уровень вложенности вида деятельности
    
    Args:
        db: Сессия базы данных
        activity_id: Идентификатор вида деятельности
        current_level: Текущий уровень вложенности
        
    Returns:
        int: Уровень вложенности
    """
    if current_level > 3:
        raise ValueError("Activity nesting exceeds 3 levels")
    activity = db.query(models.Activity).filter(
        models.Activity.id == activity_id
    ).first()
    if not activity or not activity.parent_id:
        return current_level
    return get_activity_level(db, activity.parent_id, current_level + 1)


def create_activity(db: Session, activity: schemas.ActivityBase):
    """
    Создать новый вид деятельности
    
    Args:
        db: Сессия базы данных
        activity: Данные нового вида деятельности
        
    Returns:
        Activity: Созданный вид деятельности
        
    Raises:
        ValueError: Если превышен максимальный уровень вложенности
    """
    # Проверяем ограничение на 3 уровня вложенности
    if activity.parent_id:
        level = get_activity_level(db, activity.parent_id) + 1
        if level > 3:
            raise ValueError(
                "Cannot create activity: exceeds 3 nesting levels"
            )
    db_activity = models.Activity(**activity.dict())
    db.add(db_activity)
    db.commit()
    db.refresh(db_activity)
    return db_activity


def get_activities(db: Session) -> List[models.Activity]:
    """
    Получить все виды деятельности
    
    Args:
        db: Сессия базы данных
        
    Returns:
        List[Activity]: Список всех видов деятельности
    """
    return db.query(models.Activity).options(
        joinedload(models.Activity.children)
    ).all()


def create_building(db: Session, building: schemas.BuildingBase):
    """
    Создать новое здание
    
    Args:
        db: Сессия базы данных
        building: Данные нового здания
        
    Returns:
        Building: Созданное здание
    """
    db_building = models.Building(**building.dict())
    db.add(db_building)
    db.commit()
    db.refresh(db_building)
    return db_building


def create_organization(db: Session, org: schemas.OrganizationBase):
    """
    Создать новую организацию
    
    Args:
        db: Сессия базы данных
        org: Данные новой организации
        
    Returns:
        Organization: Созданная организация
    """
    db_org = models.Organization(name=org.name, building_id=org.building_id)
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    for phone in org.phones:
        db_phone = models.Phone(phone=phone.phone, organization_id=db_org.id)
        db.add(db_phone)
    for act_id in org.activity_ids:
        act = db.query(models.Activity).filter(
            models.Activity.id == act_id
        ).first()
        if act:
            db_org.activities.append(act)
    db.commit()
    db.refresh(db_org)
    return db_org


def get_organizations_in_building(
    db: Session, 
    building_id: int
) -> List[models.Organization]:
    """
    Получить организации в здании
    
    Args:
        db: Сессия базы данных
        building_id: Идентификатор здания
        
    Returns:
        List[Organization]: Список организаций в здании
    """
    return db.query(models.Organization).filter(
        models.Organization.building_id == building_id
    ).options(
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities),
        joinedload(models.Organization.building)
    ).all()


def get_organizations_by_activity(
    db: Session, 
    activity_id: int, 
    include_sub: bool = False
) -> List[models.Organization]:
    """
    Получить организации по виду деятельности
    
    Args:
        db: Сессия базы данных
        activity_id: Идентификатор вида деятельности
        include_sub: Включать ли подчиненные виды деятельности
        
    Returns:
        List[Organization]: Список организаций
    """
    activity_ids = [activity_id]
    if include_sub:
        activity_ids += get_descendant_activity_ids(db, activity_id)
    return db.query(models.Organization).join(
        models.organization_activities
    ).filter(
        models.organization_activities.c.activity_id.in_(activity_ids)
    ).options(
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities),
        joinedload(models.Organization.building)
    ).distinct().all()


def get_descendant_activity_ids(
    db: Session, 
    activity_id: int, 
    descendants: List[int] = None
) -> List[int]:
    """
    Получить идентификаторы всех потомков вида деятельности
    
    Args:
        db: Сессия базы данных
        activity_id: Идентификатор вида деятельности
        descendants: Список идентификаторов потомков
        
    Returns:
        List[int]: Список идентификаторов потомков
    """
    if descendants is None:
        descendants = []
    children = db.query(models.Activity).filter(
        models.Activity.parent_id == activity_id
    ).all()
    for child in children:
        descendants.append(child.id)
        get_descendant_activity_ids(db, child.id, descendants)
    return descendants


def get_organizations_by_geo(
    db: Session, 
    lat: float, 
    lon: float, 
    radius_km: Optional[float] = None, 
    min_lat: Optional[float] = None, 
    max_lat: Optional[float] = None, 
    min_lon: Optional[float] = None, 
    max_lon: Optional[float] = None
):
    """
    Получить организации по географическим координатам
    
    Args:
        db: Сессия базы данных
        lat: Широта центральной точки
        lon: Долгота центральной точки
        radius_km: Радиус поиска в километрах
        min_lat: Минимальная широта (для прямоугольной области)
        max_lat: Максимальная широта (для прямоугольной области)
        min_lon: Минимальная долгота (для прямоугольной области)
        max_lon: Максимальная долгота (для прямоугольной области)
        
    Returns:
        List[Organization]: Список организаций
        
    Raises:
        ValueError: Если не предоставлены необходимые параметры
    """
    if radius_km:
        # Формула гаверсинуса в SQL (расстояние в км)
        distance = 6371 * func.acos(
            func.cos(func.radians(lat)) * 
            func.cos(func.radians(models.Building.latitude)) * 
            func.cos(
                func.radians(models.Building.longitude) - func.radians(lon)
            ) +
            func.sin(func.radians(lat)) * 
            func.sin(func.radians(models.Building.latitude))
        )
        buildings = db.query(models.Building).filter(
            distance <= radius_km
        ).all()
    elif min_lat and max_lat and min_lon and max_lon:
        buildings = db.query(models.Building).filter(
            models.Building.latitude.between(min_lat, max_lat),
            models.Building.longitude.between(min_lon, max_lon)
        ).all()
    else:
        raise ValueError("Provide either radius or bounding box")
    building_ids = [b.id for b in buildings]
    return db.query(models.Organization).filter(
        models.Organization.building_id.in_(building_ids)
    ).options(
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities),
        joinedload(models.Organization.building)
    ).all()


def get_buildings(db: Session) -> List[models.Building]:
    """
    Получить все здания
    
    Args:
        db: Сессия базы данных
        
    Returns:
        List[Building]: Список всех зданий
    """
    return db.query(models.Building).all()


def get_organization(db: Session, org_id: int) -> models.Organization:
    """
    Получить организацию по идентификатору
    
    Args:
        db: Сессия базы данных
        org_id: Идентификатор организации
        
    Returns:
        Organization: Организация или None
    """
    return db.query(models.Organization).filter(
        models.Organization.id == org_id
    ).options(
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities),
        joinedload(models.Organization.building)
    ).first()


def search_organizations_by_name(
    db: Session, 
    name: str
) -> List[models.Organization]:
    """
    Поиск организаций по названию
    
    Args:
        db: Сессия базы данных
        name: Название организации (частичное совпадение)
        
    Returns:
        List[Organization]: Список найденных организаций
    """
    return db.query(models.Organization).filter(
        models.Organization.name.ilike(f"%{name}%")
    ).options(
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities),
        joinedload(models.Organization.building)
    ).all()