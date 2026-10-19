"""HTTP routes for the room module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.presentation.http.rooms_schemas_room import (
    CreateRoomBody,
    RoomListResponse,
    RoomResponse,
    UpdateRoomBody,
)
from app.resources import ResourcesDependency, RoomOperations, get_session
from app.shared.resource_http import unwrap_resource

room_router = APIRouter(
    prefix="/rooms",
    tags=["Room"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
room_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_room_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> RoomOperations:
    return resources.room_use_cases(session)


RoomDependency = Annotated[RoomOperations, Depends(get_room_service)]


@room_router.post(
    "",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=room_write_access,
)
def create_room(body: CreateRoomBody, service: RoomDependency) -> RoomResponse:
    return RoomResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@room_router.get("", response_model=RoomListResponse)
def list_room(
    service: RoomDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> RoomListResponse:
    items, total = service.list_page.execute(page, limit)
    return RoomListResponse(
        items=[RoomResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@room_router.get("/{id}", response_model=RoomResponse)
def get_room(id: UUID, service: RoomDependency) -> RoomResponse:
    return RoomResponse.model_validate(unwrap_resource(service.get.execute((str(id),))))


@room_router.patch("/{id}", response_model=RoomResponse, dependencies=room_write_access)
def update_room(
    id: UUID, body: UpdateRoomBody, service: RoomDependency
) -> RoomResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return RoomResponse.model_validate(unwrap_resource(result))


@room_router.delete(
    "/{id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=room_write_access
)
def delete_room(id: UUID, service: RoomDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)
