# 会议室数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import datetime

from pydantic import BaseModel, Field


class MeetingRoomCreate(BaseModel):
    room_name: str = Field(alias="roomName", min_length=1, max_length=100)
    room_code: str = Field(alias="roomCode", min_length=1, max_length=50)
    location: str | None = None
    capacity: int = 0
    equipment: str | None = None
    status: str = "ACTIVE"


class MeetingRoomUpdate(BaseModel):
    room_name: str = Field(alias="roomName", min_length=1, max_length=100)
    location: str | None = None
    capacity: int = 0
    equipment: str | None = None
    status: str


class MeetingRoomResponse(BaseModel):
    id: int
    room_name: str = Field(alias="roomName")
    room_code: str = Field(alias="roomCode")
    location: str | None
    capacity: int
    equipment: str | None
    status: str


class MeetingRoomListResponse(BaseModel):
    room_list: list[MeetingRoomResponse] = Field(alias="roomList")
    total: int


class MeetingBookingCreate(BaseModel):
    room_id: int = Field(alias="roomId")
    subject: str = Field(min_length=1, max_length=200)
    start_time: datetime = Field(alias="startTime")
    end_time: datetime = Field(alias="endTime")
    participant_ids: list[int] = Field(default=[], alias="participantIds")


class MeetingBookingCancel(BaseModel):
    cancel_reason: str | None = Field(default=None, alias="cancelReason")


class MeetingBookingResponse(BaseModel):
    id: int
    room_id: int = Field(alias="roomId")
    organizer_id: int = Field(alias="organizerId")
    subject: str
    start_time: datetime = Field(alias="startTime")
    end_time: datetime = Field(alias="endTime")
    status: str
    participant_ids: list[int] = Field(default=[], alias="participantIds")


class MeetingBookingListResponse(BaseModel):
    booking_list: list[MeetingBookingResponse] = Field(alias="bookingList")
