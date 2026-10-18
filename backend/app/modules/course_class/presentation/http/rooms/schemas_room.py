from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.course_class.domain.enums import RoomStatus


class CreateRoomBody(BaseModel):
    code: str = Field(max_length=20, min_length=1)
    building: str = Field(max_length=100, min_length=1)
    capacity: int = Field(ge=1, le=32767)
    status: RoomStatus = Field(default=RoomStatus.AVAILABLE)


class UpdateRoomBody(BaseModel):
    code: str | None = Field(default=None, max_length=20, min_length=1)
    building: str | None = Field(default=None, max_length=100, min_length=1)
    capacity: int | None = Field(default=None, ge=1, le=32767)
    status: RoomStatus | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    building: str
    capacity: int
    status: RoomStatus


class RoomListResponse(BaseModel):
    items: list[RoomResponse]
    page: int
    limit: int
    total: int
