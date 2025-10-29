from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from .database import Base

# Таблица связей многие-ко-многим между организациями и видами деятельности
organization_activities = Table(
    'organization_activities',
    Base.metadata,
    Column('organization_id', 
           Integer, 
           ForeignKey('organizations.id'), 
           primary_key=True),
    Column('activity_id', 
           Integer, 
           ForeignKey('activities.id'), 
           primary_key=True)
)


class Building(Base):
    """Модель здания"""
    __tablename__ = 'buildings'

    id = Column(Integer, primary_key=True, index=True)
    address = Column(String, unique=True, index=True)
    latitude = Column(Float)
    longitude = Column(Float)

    # Отношение один-ко-многим с организациями
    organizations = relationship("Organization", back_populates="building")


class Activity(Base):
    """Модель вида деятельности"""
    __tablename__ = 'activities'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    parent_id = Column(Integer, ForeignKey('activities.id'), nullable=True)

    # Отношения для древовидной структуры
    parent = relationship("Activity", 
                          remote_side=[id], 
                          back_populates="children")
    children = relationship("Activity", back_populates="parent")
    # Отношение многие-ко-многим с организациями
    organizations = relationship(
        "Organization", 
        secondary=organization_activities, 
        back_populates="activities")


class Organization(Base):
    """Модель организации"""
    __tablename__ = 'organizations'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    building_id = Column(Integer, ForeignKey('buildings.id'))

    # Отношения
    building = relationship("Building", back_populates="organizations")
    phones = relationship("Phone", back_populates="organization")
    activities = relationship(
        "Activity", 
        secondary=organization_activities, 
        back_populates="organizations")


class Phone(Base):
    """Модель телефона"""
    __tablename__ = 'phones'

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String)
    organization_id = Column(Integer, ForeignKey('organizations.id'))

    # Отношение многие-к-одному с организацией
    organization = relationship("Organization", back_populates="phones")