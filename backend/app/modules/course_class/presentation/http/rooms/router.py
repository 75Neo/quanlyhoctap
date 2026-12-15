"""HTTP routes for the room module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.application.commands.rooms.create_room import CreateRoom
from app.modules.course_class.application.commands.rooms.delete_room import DeleteRoom
from app.modules.course_class.application.commands.rooms.update_room import UpdateRoom
from app.modules.course_class.application.queries.rooms.get_room import GetRoom
from app.modules.course_class.application.queries.rooms.list_rooms import ListRooms
from app.modules.course_class.domain.types.room_status import RoomStatus
from app.modules.course_class.presentation.http.dependencies import (
    RoomCommandsDependency,
    RoomQueriesDependency,
)
from app.modules.course_class.presentation.http.rooms.schemas import (
    CreateRoomBody,
    RoomListResponse,
    RoomResponse,
    UpdateRoomBody,
)
from app.shared.http import unwrap_resource

room_router = APIRouter(
    prefix="/rooms",
    tags=["Room"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
room_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@room_router.post(
    "",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=room_write_access,
)
def create_room(body: CreateRoomBody, commands: RoomCommandsDependency) -> RoomResponse:
    return RoomResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateRoom(body.model_dump())))
    )


@room_router.get("", response_model=RoomListResponse)
def list_room(
    queries: RoomQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[RoomStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> RoomListResponse:
    listed = queries.list_page.handle(
        ListRooms(page, limit, status=status_filter, search=search)
    )
    return RoomListResponse(
        items=[RoomResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@room_router.get("/{id}", response_model=RoomResponse)
def get_room(id: UUID, queries: RoomQueriesDependency) -> RoomResponse:
    return RoomResponse.model_validate(
        unwrap_resource(queries.get.handle(GetRoom((str(id),))))
    )


@room_router.patch("/{id}", response_model=RoomResponse, dependencies=room_write_access)
def update_room(
    id: UUID, body: UpdateRoomBody, commands: RoomCommandsDependency
) -> RoomResponse:
    result = commands.update.handle(
        UpdateRoom((str(id),), body.model_dump(exclude_unset=True))
    )
    return RoomResponse.model_validate(unwrap_resource(result))


@room_router.delete(
    "/{id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=room_write_access
)
def delete_room(id: UUID, commands: RoomCommandsDependency) -> Response:
    unwrap_resource(commands.delete.handle(DeleteRoom((str(id),))))
    return Response(status_code=204)
