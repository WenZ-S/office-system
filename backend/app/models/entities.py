# 数据模型地图：这里是所有 SQLAlchemy ORM 实体，表结构应与 docs/office_init.sql 同步。
# 阅读提示：类名按业务域分组，Org* 是组织员工，Sys* 是账号权限，Approval/Attendance/Asset 等对应业务模块。
from datetime import date, datetime

from sqlalchemy import BigInteger, Date, DateTime, Integer, JSON, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class OrgDepartment(Base):
    __tablename__ = "org_department"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    parent_id: Mapped[int] = mapped_column(BigInteger)
    dept_name: Mapped[str] = mapped_column(String(100))
    dept_code: Mapped[str] = mapped_column(String(50))
    leader_id: Mapped[int | None] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class OrgPosition(Base):
    __tablename__ = "org_position"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    dept_id: Mapped[int] = mapped_column(BigInteger)
    position_name: Mapped[str] = mapped_column(String(100))
    position_code: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class OrgEmployee(Base):
    __tablename__ = "org_employee"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    employee_no: Mapped[str] = mapped_column(String(50))
    real_name: Mapped[str] = mapped_column(String(100))
    mobile: Mapped[str] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(100))
    dept_id: Mapped[int] = mapped_column(BigInteger)
    position_id: Mapped[int] = mapped_column(BigInteger)
    entry_date: Mapped[date] = mapped_column(Date)
    leave_date: Mapped[date | None] = mapped_column(Date)
    employee_status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class SysUser(Base):
    __tablename__ = "sys_user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    employee_id: Mapped[int] = mapped_column(BigInteger)
    username: Mapped[str] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class SysRole(Base):
    __tablename__ = "sys_role"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role_name: Mapped[str] = mapped_column(String(100))
    role_code: Mapped[str] = mapped_column(String(100))
    data_scope: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class SysMenu(Base):
    __tablename__ = "sys_menu"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    parent_id: Mapped[int] = mapped_column(BigInteger)
    menu_name: Mapped[str] = mapped_column(String(100))
    menu_code: Mapped[str] = mapped_column(String(100))
    menu_type: Mapped[str] = mapped_column(String(20))
    path: Mapped[str | None] = mapped_column(String(255))
    component: Mapped[str | None] = mapped_column(String(255))


class SysUserRole(Base):
    __tablename__ = "sys_user_role"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger)
    role_id: Mapped[int] = mapped_column(BigInteger)


class SysRoleMenu(Base):
    __tablename__ = "sys_role_menu"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(BigInteger)
    menu_id: Mapped[int] = mapped_column(BigInteger)


class SysLoginLog(Base):
    __tablename__ = "sys_login_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[int | None] = mapped_column(BigInteger)
    login_result: Mapped[str] = mapped_column(String(20))
    logged_at: Mapped[datetime] = mapped_column(DateTime)


class SysDictType(Base):
    __tablename__ = "sys_dict_type"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    dict_name: Mapped[str] = mapped_column(String(100))
    dict_code: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class SysDictItem(Base):
    __tablename__ = "sys_dict_item"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    dict_type_id: Mapped[int] = mapped_column(BigInteger)
    item_label: Mapped[str] = mapped_column(String(100))
    item_value: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class SysConfig(Base):
    __tablename__ = "sys_config"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    config_key: Mapped[str] = mapped_column(String(100))
    config_value: Mapped[str | None] = mapped_column(Text)
    config_name: Mapped[str] = mapped_column(String(100))


class SysOperationLog(Base):
    __tablename__ = "sys_operation_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(BigInteger)
    employee_id: Mapped[int | None] = mapped_column(BigInteger)
    module_name: Mapped[str] = mapped_column(String(100))
    operation_type: Mapped[str] = mapped_column(String(50))
    operated_at: Mapped[datetime] = mapped_column(DateTime)


class SysTodo(Base):
    __tablename__ = "sys_todo"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    employee_id: Mapped[int] = mapped_column(BigInteger)
    title: Mapped[str] = mapped_column(String(200))
    biz_type: Mapped[str] = mapped_column(String(50))
    biz_id: Mapped[int] = mapped_column(BigInteger)
    priority: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)


class ApprovalInstance(Base):
    __tablename__ = "approval_instance"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    instance_no: Mapped[str] = mapped_column(String(50))
    type_id: Mapped[int] = mapped_column(BigInteger)
    applicant_id: Mapped[int] = mapped_column(BigInteger)
    title: Mapped[str] = mapped_column(String(200))
    form_data: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(30))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted: Mapped[int] = mapped_column(Integer)


class ApprovalType(Base):
    __tablename__ = "approval_type"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    type_name: Mapped[str] = mapped_column(String(100))
    type_code: Mapped[str] = mapped_column(String(100))
    form_schema: Mapped[dict | None] = mapped_column(JSON)
    flow_config: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class ApprovalTask(Base):
    __tablename__ = "approval_task"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instance_id: Mapped[int] = mapped_column(BigInteger)
    node_name: Mapped[str] = mapped_column(String(100))
    approver_id: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(30))
    handled_at: Mapped[datetime | None] = mapped_column(DateTime)


class ApprovalRecord(Base):
    __tablename__ = "approval_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instance_id: Mapped[int] = mapped_column(BigInteger)
    task_id: Mapped[int | None] = mapped_column(BigInteger)
    operator_id: Mapped[int] = mapped_column(BigInteger)
    action: Mapped[str] = mapped_column(String(30))
    comment: Mapped[str | None] = mapped_column(String(1000))
    operated_at: Mapped[datetime] = mapped_column(DateTime)


class AttendanceDaily(Base):
    __tablename__ = "attendance_daily"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    employee_id: Mapped[int] = mapped_column(BigInteger)
    dept_id: Mapped[int] = mapped_column(BigInteger)
    attendance_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(30))
    on_duty_time: Mapped[datetime | None] = mapped_column(DateTime)
    off_duty_time: Mapped[datetime | None] = mapped_column(DateTime)


class AttendanceRule(Base):
    __tablename__ = "attendance_rule"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    rule_name: Mapped[str] = mapped_column(String(100))
    work_days: Mapped[str] = mapped_column(String(50))
    work_start_time: Mapped[object] = mapped_column(Time)
    work_end_time: Mapped[object] = mapped_column(Time)
    dept_scope: Mapped[list | dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class AttendanceClockRecord(Base):
    __tablename__ = "attendance_clock_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(BigInteger)
    clock_date: Mapped[date] = mapped_column(Date)
    clock_time: Mapped[datetime] = mapped_column(DateTime)
    clock_type: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime)


class NoticeAnnouncement(Base):
    __tablename__ = "notice_announcement"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    notice_type: Mapped[str] = mapped_column(String(50))
    content: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30))
    publish_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_by: Mapped[int] = mapped_column(BigInteger)
    deleted: Mapped[int] = mapped_column(Integer)


class NoticeScope(Base):
    __tablename__ = "notice_scope"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    notice_id: Mapped[int] = mapped_column(BigInteger)
    scope_type: Mapped[str] = mapped_column(String(20))
    scope_id: Mapped[int | None] = mapped_column(BigInteger)


class NoticeReadRecord(Base):
    __tablename__ = "notice_read_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    notice_id: Mapped[int] = mapped_column(BigInteger)
    employee_id: Mapped[int] = mapped_column(BigInteger)
    read_at: Mapped[datetime | None] = mapped_column(DateTime)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)


class MeetingRoom(Base):
    __tablename__ = "meeting_room"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    room_name: Mapped[str] = mapped_column(String(100))
    room_code: Mapped[str] = mapped_column(String(50))
    location: Mapped[str | None] = mapped_column(String(255))
    capacity: Mapped[int] = mapped_column(Integer)
    equipment: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class MeetingBooking(Base):
    __tablename__ = "meeting_booking"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    room_id: Mapped[int] = mapped_column(BigInteger)
    organizer_id: Mapped[int] = mapped_column(BigInteger)
    subject: Mapped[str] = mapped_column(String(200))
    start_time: Mapped[datetime] = mapped_column(DateTime)
    end_time: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(30))
    deleted: Mapped[int] = mapped_column(Integer)


class MeetingParticipant(Base):
    __tablename__ = "meeting_participant"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(BigInteger)
    employee_id: Mapped[int] = mapped_column(BigInteger)


class FileFolder(Base):
    __tablename__ = "file_folder"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    parent_id: Mapped[int] = mapped_column(BigInteger)
    folder_name: Mapped[str] = mapped_column(String(200))
    owner_id: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class FileInfo(Base):
    __tablename__ = "file_info"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    folder_id: Mapped[int] = mapped_column(BigInteger)
    file_name: Mapped[str] = mapped_column(String(255))
    file_size: Mapped[int] = mapped_column(BigInteger)
    storage_path: Mapped[str] = mapped_column(String(500))
    owner_id: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20))
    deleted: Mapped[int] = mapped_column(Integer)


class FileVersion(Base):
    __tablename__ = "file_version"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    file_id: Mapped[int] = mapped_column(BigInteger)
    version_no: Mapped[int] = mapped_column(Integer)
    storage_path: Mapped[str] = mapped_column(String(500))
    uploaded_by: Mapped[int] = mapped_column(BigInteger)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime)


class FilePermission(Base):
    __tablename__ = "file_permission"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    target_type: Mapped[str] = mapped_column(String(20))
    target_id: Mapped[int] = mapped_column(BigInteger)
    subject_type: Mapped[str] = mapped_column(String(20))
    subject_id: Mapped[int] = mapped_column(BigInteger)
    permission_type: Mapped[str] = mapped_column(String(20))


class AssetInfo(Base):
    __tablename__ = "asset_info"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    asset_no: Mapped[str] = mapped_column(String(50))
    asset_name: Mapped[str] = mapped_column(String(200))
    asset_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(30))
    responsible_employee_id: Mapped[int | None] = mapped_column(BigInteger)
    dept_id: Mapped[int | None] = mapped_column(BigInteger)
    deleted: Mapped[int] = mapped_column(Integer)


class AssetOperationRecord(Base):
    __tablename__ = "asset_operation_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(BigInteger)
    operation_type: Mapped[str] = mapped_column(String(30))
    before_status: Mapped[str | None] = mapped_column(String(30))
    after_status: Mapped[str] = mapped_column(String(30))
    employee_id: Mapped[int | None] = mapped_column(BigInteger)
    operated_by: Mapped[int] = mapped_column(BigInteger)
    operated_at: Mapped[datetime] = mapped_column(DateTime)


class AssetCheck(Base):
    __tablename__ = "asset_check"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    check_no: Mapped[str] = mapped_column(String(50))
    check_name: Mapped[str] = mapped_column(String(200))
    dept_id: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(30))
    deleted: Mapped[int] = mapped_column(Integer)


class AssetCheckDetail(Base):
    __tablename__ = "asset_check_detail"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    check_id: Mapped[int] = mapped_column(BigInteger)
    asset_id: Mapped[int] = mapped_column(BigInteger)
    actual_status: Mapped[str] = mapped_column(String(30))
    result: Mapped[str] = mapped_column(String(30))
    checked_by: Mapped[int] = mapped_column(BigInteger)
