# 会议室路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/meeting_service.py。
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.meeting import (
    MeetingBookingCancel,
    MeetingBookingCreate,
    MeetingBookingListResponse,
    MeetingBookingResponse,
    MeetingRoomCreate,
    MeetingRoomListResponse,
    MeetingRoomResponse,
    MeetingRoomUpdate,
)
from app.services.meeting_service import cancel_booking, create_booking, create_room, delete_room, get_booking_calendar, get_rooms, update_room

router = APIRouter(prefix="/api/meeting", tags=["会议室"])


@router.get("/rooms", response_model=MeetingRoomListResponse)
def list_rooms_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingRoomListResponse:
    return get_rooms(db, keyword, status_value, page, page_size)


@router.post("/rooms", response_model=MeetingRoomResponse)
def create_room_api(
    payload: MeetingRoomCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> MeetingRoomResponse:
    return create_room(db, payload)


@router.put("/rooms/{room_id}", response_model=MeetingRoomResponse)
def update_room_api(
    room_id: int,
    payload: MeetingRoomUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> MeetingRoomResponse:
    return update_room(db, room_id, payload)


@router.delete("/rooms/{room_id}", response_model=SuccessResponse)
def delete_room_api(
    room_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_room(db, room_id)
    return SuccessResponse()


@router.get("/bookings/calendar", response_model=MeetingBookingListResponse)
def booking_calendar_api(
    room_id: int | None = Query(default=None, alias="roomId"),
    start_date: date = Query(alias="startDate"),
    end_date: date = Query(alias="endDate"),
    _: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingBookingListResponse:
    return get_booking_calendar(db, room_id, start_date, end_date)


@router.post("/bookings", response_model=MeetingBookingResponse)
def create_booking_api(
    payload: MeetingBookingCreate,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeetingBookingResponse:
    return create_booking(db, payload, current_user.employee_id)


@router.put("/bookings/{booking_id}/cancel", response_model=SuccessResponse)
def cancel_booking_api(
    booking_id: int,
    payload: MeetingBookingCancel,
    _: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    cancel_booking(db, booking_id)
    return SuccessResponse()
