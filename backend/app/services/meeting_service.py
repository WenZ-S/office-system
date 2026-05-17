# 会议室服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.entities import MeetingBooking, MeetingParticipant, MeetingRoom
from app.schemas.meeting import (
    MeetingBookingCreate,
    MeetingBookingListResponse,
    MeetingBookingResponse,
    MeetingRoomCreate,
    MeetingRoomListResponse,
    MeetingRoomResponse,
    MeetingRoomUpdate,
)


def _room_response(row: MeetingRoom) -> MeetingRoomResponse:
    return MeetingRoomResponse(
        id=row.id,
        roomName=row.room_name,
        roomCode=row.room_code,
        location=row.location,
        capacity=row.capacity,
        equipment=row.equipment,
        status=row.status,
    )


def _booking_response(db: Session, row: MeetingBooking) -> MeetingBookingResponse:
    participant_ids = list(
        db.scalars(select(MeetingParticipant.employee_id).where(MeetingParticipant.booking_id == row.id)).all()
    )
    return MeetingBookingResponse(
        id=row.id,
        roomId=row.room_id,
        organizerId=row.organizer_id,
        subject=row.subject,
        startTime=row.start_time,
        endTime=row.end_time,
        status=row.status,
        participantIds=participant_ids,
    )


def get_rooms(db: Session, keyword: str | None, status_value: str | None, page: int, page_size: int) -> MeetingRoomListResponse:
    conditions = [MeetingRoom.deleted == 0]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(or_(MeetingRoom.room_name.like(like_value), MeetingRoom.room_code.like(like_value)))
    if status_value:
        conditions.append(MeetingRoom.status == status_value)

    total = db.scalar(select(func.count()).select_from(MeetingRoom).where(*conditions)) or 0
    rows = db.scalars(
        select(MeetingRoom)
        .where(*conditions)
        .order_by(MeetingRoom.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return MeetingRoomListResponse(roomList=[_room_response(row) for row in rows], total=total)


def create_room(db: Session, payload: MeetingRoomCreate) -> MeetingRoomResponse:
    exists = db.scalar(select(MeetingRoom.id).where(MeetingRoom.room_code == payload.room_code, MeetingRoom.deleted == 0))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="会议室编码已存在")
    row = MeetingRoom(
        room_name=payload.room_name,
        room_code=payload.room_code,
        location=payload.location,
        capacity=payload.capacity,
        equipment=payload.equipment,
        status=payload.status,
        deleted=0,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _room_response(row)


def update_room(db: Session, room_id: int, payload: MeetingRoomUpdate) -> MeetingRoomResponse:
    row = db.get(MeetingRoom, room_id)
    if not row or row.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会议室不存在")
    row.room_name = payload.room_name
    row.location = payload.location
    row.capacity = payload.capacity
    row.equipment = payload.equipment
    row.status = payload.status
    db.commit()
    db.refresh(row)
    return _room_response(row)


def delete_room(db: Session, room_id: int) -> None:
    row = db.get(MeetingRoom, room_id)
    if not row or row.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会议室不存在")
    active_booking_count = db.scalar(
        select(func.count()).select_from(MeetingBooking).where(
            MeetingBooking.room_id == room_id,
            MeetingBooking.status == "BOOKED",
            MeetingBooking.deleted == 0,
        )
    ) or 0
    if active_booking_count:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="会议室存在有效预订，不能删除")
    row.deleted = 1
    db.commit()


def get_booking_calendar(db: Session, room_id: int | None, start_date: date, end_date: date) -> MeetingBookingListResponse:
    start_time = datetime.combine(start_date, datetime.min.time())
    end_time = datetime.combine(end_date, datetime.max.time())
    conditions = [
        MeetingBooking.deleted == 0,
        MeetingBooking.start_time <= end_time,
        MeetingBooking.end_time >= start_time,
    ]
    if room_id:
        conditions.append(MeetingBooking.room_id == room_id)
    rows = db.scalars(select(MeetingBooking).where(*conditions).order_by(MeetingBooking.start_time)).all()
    return MeetingBookingListResponse(bookingList=[_booking_response(db, row) for row in rows])


def _ensure_no_conflict(db: Session, room_id: int, start_time: datetime, end_time: datetime, exclude_id: int | None = None) -> None:
    conditions = [
        MeetingBooking.room_id == room_id,
        MeetingBooking.status == "BOOKED",
        MeetingBooking.deleted == 0,
        MeetingBooking.start_time < end_time,
        MeetingBooking.end_time > start_time,
    ]
    if exclude_id:
        conditions.append(MeetingBooking.id != exclude_id)
    exists = db.scalar(select(MeetingBooking.id).where(*conditions))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该时间段会议室已被预订")


def create_booking(db: Session, payload: MeetingBookingCreate, organizer_id: int) -> MeetingBookingResponse:
    room = db.get(MeetingRoom, payload.room_id)
    if not room or room.deleted != 0 or room.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="会议室不存在或已停用")
    if payload.end_time <= payload.start_time:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="结束时间必须晚于开始时间")

    _ensure_no_conflict(db, payload.room_id, payload.start_time, payload.end_time)
    booking = MeetingBooking(
        room_id=payload.room_id,
        organizer_id=organizer_id,
        subject=payload.subject,
        start_time=payload.start_time,
        end_time=payload.end_time,
        status="BOOKED",
        deleted=0,
    )
    db.add(booking)
    db.flush()
    for employee_id in sorted(set(payload.participant_ids + [organizer_id])):
        db.add(MeetingParticipant(booking_id=booking.id, employee_id=employee_id))
    db.commit()
    db.refresh(booking)
    return _booking_response(db, booking)


def cancel_booking(db: Session, booking_id: int) -> None:
    booking = db.get(MeetingBooking, booking_id)
    if not booking or booking.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="预订不存在")
    if booking.status != "BOOKED":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该预订不可取消")
    booking.status = "CANCELLED"
    db.commit()
