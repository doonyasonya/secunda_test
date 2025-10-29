from pydantic import BaseModel
from typing import List, Optional


class PhoneBase(BaseModel):
    """Базовая модель телефона"""
    phone: str


class Phone(PhoneBase):
    """Модель телефона с идентификатором"""
    id: int

    class Config:
        from_attributes = True


class ActivityBase(BaseModel):
    """Базовая модель вида деятельности"""
    name: str
    parent_id: Optional[int] = None


class Activity(ActivityBase):
    """Модель вида деятельности с идентификатором и детьми"""
    id: int
    children: List["Activity"] = []

    class Config:
        from_attributes = True


class BuildingBase(BaseModel):
    """Базовая модель здания"""
    address: str
    latitude: float
    longitude: float


class Building(BuildingBase):
    """Модель здания с идентификатором"""
    id: int

    class Config:
        from_attributes = True


class OrganizationBase(BaseModel):
    """Базовая модель организации"""
    name: str
    building_id: int
    phones: List[PhoneBase] = []
    activity_ids: List[int] = []


class Organization(OrganizationBase):
    """Модель организации с идентификатором и связями"""
    id: int
    phones: List[Phone] = []
    activities: List[Activity] = []

    class Config:
        from_attributes = True