from fastapi import APIRouter

from helpdesk_api.api.v1.endpoints import auth, clients, equipments, health, tickets

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(clients.router)
api_v1_router.include_router(equipments.router)
api_v1_router.include_router(tickets.router)
