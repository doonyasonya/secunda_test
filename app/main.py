from fastapi import FastAPI
from .routers import organizations, buildings, activities

# Создание экземпляра FastAPI приложения
app = FastAPI(
    title="Organization Directory API",
    description="REST API for Organizations, Buildings, and Activities",
    version="1.0.0"
)

# Подключение маршрутов
app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)