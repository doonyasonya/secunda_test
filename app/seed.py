from .database import SessionLocal, engine
from . import models, schemas, crud

# Создание таблиц в базе данных
models.Base.metadata.create_all(bind=engine)

# Получение сессии базы данных
db = SessionLocal()

# Проверка наличия данных в таблицах
existing_activities = db.query(models.Activity).count()
existing_buildings = db.query(models.Building).count()
existing_organizations = db.query(models.Organization).count()

# Заполнение данными только если база данных пуста
should_seed = (
    existing_activities == 0 and 
    existing_buildings == 0 and 
    existing_organizations == 0
)

if should_seed:
    # Создание видов деятельности (дерево)
    eda = crud.create_activity(db, schemas.ActivityBase(name="Еда"))
    myasnaya = crud.create_activity(
        db, 
        schemas.ActivityBase(name="Мясная продукция", parent_id=eda.id)
    )
    molocnaya = crud.create_activity(
        db, 
        schemas.ActivityBase(name="Молочная продукция", parent_id=eda.id)
    )
    avto = crud.create_activity(db, schemas.ActivityBase(name="Автомобили"))
    gruz = crud.create_activity(
        db, 
        schemas.ActivityBase(name="Грузовые", parent_id=avto.id)
    )
    legk = crud.create_activity(
        db, 
        schemas.ActivityBase(name="Легковые", parent_id=avto.id)
    )
    zapch = crud.create_activity(
        db, 
        schemas.ActivityBase(name="Запчасти", parent_id=legk.id)
    )  # Уровень 3

    # Создание зданий
    b1 = crud.create_building(
        db, 
        schemas.BuildingBase(
            address="г. Москва, ул. Ленина 1, офис 3",
            latitude=55.7558,
            longitude=37.6173
        )
    )
    b2 = crud.create_building(
        db, 
        schemas.BuildingBase(
            address="г. Москва, ул. Блюхера 32/1",
            latitude=55.76,
            longitude=37.62
        )
    )

    # Создание организаций
    org1 = crud.create_organization(
        db, 
        schemas.OrganizationBase(
            name="ООО Рога и Копыта",
            building_id=b1.id,
            phones=[
                schemas.PhoneBase(phone="2-222-222"),
                schemas.PhoneBase(phone="3-333-333")
            ],
            activity_ids=[myasnaya.id, molocnaya.id]
        )
    )

    org2 = crud.create_organization(
        db, 
        schemas.OrganizationBase(
            name="Авто Мир",
            building_id=b2.id,
            phones=[
                schemas.PhoneBase(phone="8-923-666-13-13")
            ],
            activity_ids=[zapch.id]
        )
    )

# Закрытие сессии базы данных
db.close()