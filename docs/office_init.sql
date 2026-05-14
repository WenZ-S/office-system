SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS office DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE office;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS sys_todo;
DROP TABLE IF EXISTS sys_login_log;
DROP TABLE IF EXISTS sys_operation_log;
DROP TABLE IF EXISTS sys_config;
DROP TABLE IF EXISTS sys_dict_item;
DROP TABLE IF EXISTS sys_dict_type;
DROP TABLE IF EXISTS asset_check_detail;
DROP TABLE IF EXISTS asset_check;
DROP TABLE IF EXISTS asset_operation_record;
DROP TABLE IF EXISTS asset_info;
DROP TABLE IF EXISTS file_permission;
DROP TABLE IF EXISTS file_version;
DROP TABLE IF EXISTS file_info;
DROP TABLE IF EXISTS file_folder;
DROP TABLE IF EXISTS meeting_participant;
DROP TABLE IF EXISTS meeting_booking;
DROP TABLE IF EXISTS meeting_room;
DROP TABLE IF EXISTS notice_read_record;
DROP TABLE IF EXISTS notice_scope;
DROP TABLE IF EXISTS notice_announcement;
DROP TABLE IF EXISTS attendance_daily;
DROP TABLE IF EXISTS attendance_clock_record;
DROP TABLE IF EXISTS attendance_rule;
DROP TABLE IF EXISTS approval_record;
DROP TABLE IF EXISTS approval_task;
DROP TABLE IF EXISTS approval_instance;
DROP TABLE IF EXISTS approval_type;
DROP TABLE IF EXISTS sys_role_menu;
DROP TABLE IF EXISTS sys_user_role;
DROP TABLE IF EXISTS sys_menu;
DROP TABLE IF EXISTS sys_role;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS org_employee;
DROP TABLE IF EXISTS org_position;
DROP TABLE IF EXISTS org_department;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE org_department (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  parent_id BIGINT NOT NULL DEFAULT 0,
  dept_name VARCHAR(100) NOT NULL,
  dept_code VARCHAR(50) NOT NULL,
  leader_id BIGINT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_org_department_code (dept_code),
  KEY idx_org_department_parent_id (parent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE org_position (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  dept_id BIGINT NOT NULL,
  position_name VARCHAR(100) NOT NULL,
  position_code VARCHAR(50) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_org_position_code (position_code),
  KEY idx_org_position_dept_id (dept_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE org_employee (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  employee_no VARCHAR(50) NOT NULL,
  real_name VARCHAR(100) NOT NULL,
  mobile VARCHAR(30) NOT NULL,
  email VARCHAR(100) NULL,
  dept_id BIGINT NOT NULL,
  position_id BIGINT NOT NULL,
  entry_date DATE NOT NULL,
  leave_date DATE NULL,
  employee_status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_org_employee_no (employee_no),
  UNIQUE KEY uk_org_employee_mobile (mobile),
  KEY idx_org_employee_dept_id (dept_id),
  KEY idx_org_employee_position_id (position_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_user (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  employee_id BIGINT NOT NULL,
  username VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_sys_user_employee_id (employee_id),
  UNIQUE KEY uk_sys_user_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_role (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  role_name VARCHAR(100) NOT NULL,
  role_code VARCHAR(100) NOT NULL,
  data_scope VARCHAR(30) NOT NULL DEFAULT 'SELF',
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_sys_role_code (role_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_menu (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  parent_id BIGINT NOT NULL DEFAULT 0,
  menu_name VARCHAR(100) NOT NULL,
  menu_code VARCHAR(100) NOT NULL,
  menu_type VARCHAR(20) NOT NULL,
  path VARCHAR(255) NULL,
  component VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sys_menu_code (menu_code),
  KEY idx_sys_menu_parent_id (parent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_user_role (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  role_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sys_user_role (user_id, role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_role_menu (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  role_id BIGINT NOT NULL,
  menu_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sys_role_menu (role_id, menu_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE approval_type (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  type_name VARCHAR(100) NOT NULL,
  type_code VARCHAR(100) NOT NULL,
  form_schema JSON NULL,
  flow_config JSON NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_approval_type_code (type_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE approval_instance (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  instance_no VARCHAR(50) NOT NULL,
  type_id BIGINT NOT NULL,
  applicant_id BIGINT NOT NULL,
  title VARCHAR(200) NOT NULL,
  form_data JSON NULL,
  status VARCHAR(30) NOT NULL,
  submitted_at DATETIME NULL,
  completed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_approval_instance_no (instance_no),
  KEY idx_approval_instance_type_id (type_id),
  KEY idx_approval_instance_applicant_id (applicant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE approval_task (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  instance_id BIGINT NOT NULL,
  node_name VARCHAR(100) NOT NULL,
  approver_id BIGINT NOT NULL,
  status VARCHAR(30) NOT NULL,
  handled_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_approval_task_instance_id (instance_id),
  KEY idx_approval_task_approver_id (approver_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE approval_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  instance_id BIGINT NOT NULL,
  task_id BIGINT NULL,
  operator_id BIGINT NOT NULL,
  action VARCHAR(30) NOT NULL,
  comment VARCHAR(1000) NULL,
  operated_at DATETIME NOT NULL,
  KEY idx_approval_record_instance_id (instance_id),
  KEY idx_approval_record_task_id (task_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE attendance_rule (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  rule_name VARCHAR(100) NOT NULL,
  work_days VARCHAR(50) NOT NULL,
  work_start_time TIME NOT NULL,
  work_end_time TIME NOT NULL,
  dept_scope JSON NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE attendance_clock_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  employee_id BIGINT NOT NULL,
  clock_date DATE NOT NULL,
  clock_time DATETIME NOT NULL,
  clock_type VARCHAR(20) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_attendance_clock_employee_date (employee_id, clock_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE attendance_daily (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  employee_id BIGINT NOT NULL,
  dept_id BIGINT NOT NULL,
  attendance_date DATE NOT NULL,
  on_duty_time DATETIME NULL,
  off_duty_time DATETIME NULL,
  status VARCHAR(30) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_attendance_daily_employee_date (employee_id, attendance_date),
  KEY idx_attendance_daily_dept_date (dept_id, attendance_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notice_announcement (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  notice_type VARCHAR(50) NOT NULL,
  content TEXT NOT NULL,
  status VARCHAR(30) NOT NULL,
  publish_at DATETIME NULL,
  created_by BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  KEY idx_notice_status_publish_at (status, publish_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notice_scope (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  notice_id BIGINT NOT NULL,
  scope_type VARCHAR(20) NOT NULL,
  scope_id BIGINT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_notice_scope_notice_id (notice_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notice_read_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  notice_id BIGINT NOT NULL,
  employee_id BIGINT NOT NULL,
  read_at DATETIME NULL,
  confirmed_at DATETIME NULL,
  UNIQUE KEY uk_notice_read_record (notice_id, employee_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE meeting_room (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  room_name VARCHAR(100) NOT NULL,
  room_code VARCHAR(50) NOT NULL,
  location VARCHAR(255) NULL,
  capacity INT NOT NULL DEFAULT 0,
  equipment VARCHAR(500) NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_meeting_room_code (room_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE meeting_booking (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  room_id BIGINT NOT NULL,
  organizer_id BIGINT NOT NULL,
  subject VARCHAR(200) NOT NULL,
  start_time DATETIME NOT NULL,
  end_time DATETIME NOT NULL,
  status VARCHAR(30) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  KEY idx_meeting_booking_room_time (room_id, start_time, end_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE meeting_participant (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  booking_id BIGINT NOT NULL,
  employee_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_meeting_participant (booking_id, employee_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE file_folder (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  parent_id BIGINT NOT NULL DEFAULT 0,
  folder_name VARCHAR(200) NOT NULL,
  owner_id BIGINT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  KEY idx_file_folder_parent_id (parent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE file_info (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  folder_id BIGINT NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_size BIGINT NOT NULL DEFAULT 0,
  storage_path VARCHAR(500) NOT NULL,
  owner_id BIGINT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  KEY idx_file_info_folder_id (folder_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE file_version (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  file_id BIGINT NOT NULL,
  version_no INT NOT NULL,
  storage_path VARCHAR(500) NOT NULL,
  uploaded_by BIGINT NOT NULL,
  uploaded_at DATETIME NOT NULL,
  UNIQUE KEY uk_file_version (file_id, version_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE file_permission (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  target_type VARCHAR(20) NOT NULL,
  target_id BIGINT NOT NULL,
  subject_type VARCHAR(20) NOT NULL,
  subject_id BIGINT NOT NULL,
  permission_type VARCHAR(20) NOT NULL,
  UNIQUE KEY uk_file_permission (target_type, target_id, subject_type, subject_id, permission_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asset_info (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  asset_no VARCHAR(50) NOT NULL,
  asset_name VARCHAR(200) NOT NULL,
  asset_type VARCHAR(50) NOT NULL,
  status VARCHAR(30) NOT NULL,
  responsible_employee_id BIGINT NULL,
  dept_id BIGINT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_asset_info_no (asset_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asset_operation_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  asset_id BIGINT NOT NULL,
  operation_type VARCHAR(30) NOT NULL,
  before_status VARCHAR(30) NULL,
  after_status VARCHAR(30) NOT NULL,
  employee_id BIGINT NULL,
  operated_by BIGINT NOT NULL,
  operated_at DATETIME NOT NULL,
  KEY idx_asset_operation_asset_id (asset_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asset_check (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  check_no VARCHAR(50) NOT NULL,
  check_name VARCHAR(200) NOT NULL,
  dept_id BIGINT NOT NULL,
  status VARCHAR(30) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_asset_check_no (check_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asset_check_detail (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  check_id BIGINT NOT NULL,
  asset_id BIGINT NOT NULL,
  actual_status VARCHAR(30) NOT NULL,
  result VARCHAR(30) NOT NULL,
  checked_by BIGINT NOT NULL,
  KEY idx_asset_check_detail_check_id (check_id),
  KEY idx_asset_check_detail_asset_id (asset_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_dict_type (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  dict_name VARCHAR(100) NOT NULL,
  dict_code VARCHAR(100) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_sys_dict_type_code (dict_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_dict_item (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  dict_type_id BIGINT NOT NULL,
  item_label VARCHAR(100) NOT NULL,
  item_value VARCHAR(100) NOT NULL,
  sort_order INT NOT NULL DEFAULT 0,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted TINYINT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_sys_dict_item (dict_type_id, item_value)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_config (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  config_key VARCHAR(100) NOT NULL,
  config_value TEXT NULL,
  config_name VARCHAR(100) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sys_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_operation_log (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT NULL,
  employee_id BIGINT NULL,
  module_name VARCHAR(100) NOT NULL,
  operation_type VARCHAR(50) NOT NULL,
  operated_at DATETIME NOT NULL,
  KEY idx_sys_operation_log_operated_at (operated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_login_log (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(100) NOT NULL,
  user_id BIGINT NULL,
  login_result VARCHAR(20) NOT NULL,
  logged_at DATETIME NOT NULL,
  KEY idx_sys_login_log_logged_at (logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sys_todo (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  employee_id BIGINT NOT NULL,
  title VARCHAR(200) NOT NULL,
  biz_type VARCHAR(50) NOT NULL,
  biz_id BIGINT NOT NULL,
  priority VARCHAR(20) NOT NULL DEFAULT 'NORMAL',
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_sys_todo_employee_status (employee_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO org_department (id, parent_id, dept_name, dept_code, leader_id, status) VALUES
(1, 0, '总经办', 'CEO', 1, 'ACTIVE'),
(2, 1, '行政人事部', 'HR_ADMIN', 2, 'ACTIVE'),
(3, 1, '财务部', 'FINANCE', 3, 'ACTIVE'),
(4, 1, '技术部', 'TECH', 4, 'ACTIVE');

INSERT INTO org_position (id, dept_id, position_name, position_code, status) VALUES
(1, 1, '总经理', 'CEO_MANAGER', 'ACTIVE'),
(2, 2, '人事行政专员', 'HR_ADMIN_STAFF', 'ACTIVE'),
(3, 3, '财务专员', 'FINANCE_STAFF', 'ACTIVE'),
(4, 4, '研发工程师', 'DEV_ENGINEER', 'ACTIVE');

INSERT INTO org_employee (id, employee_no, real_name, mobile, email, dept_id, position_id, entry_date, employee_status) VALUES
(1, 'E2026001', '管理员', '13800000001', 'admin@example.com', 1, 1, '2026-01-01', 'ACTIVE'),
(2, 'E2026002', '张人事', '13800000002', 'hr@example.com', 2, 2, '2026-01-05', 'ACTIVE'),
(3, 'E2026003', '李财务', '13800000003', 'finance@example.com', 3, 3, '2026-01-06', 'ACTIVE'),
(4, 'E2026004', '王研发', '13800000004', 'dev@example.com', 4, 4, '2026-01-07', 'ACTIVE');

INSERT INTO sys_user (id, employee_id, username, password_hash, status) VALUES
(1, 1, 'admin', '123456', 'ACTIVE'),
(2, 2, 'hr', '123456', 'ACTIVE'),
(3, 3, 'finance', '123456', 'ACTIVE'),
(4, 4, 'dev', '123456', 'ACTIVE');

INSERT INTO sys_role (id, role_name, role_code, data_scope, status) VALUES
(1, '系统管理员', 'ADMIN', 'ALL', 'ACTIVE'),
(2, '人事行政', 'HR_ADMIN', 'ALL', 'ACTIVE'),
(3, '财务人员', 'FINANCE', 'DEPT', 'ACTIVE'),
(4, '普通员工', 'EMPLOYEE', 'SELF', 'ACTIVE');

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component) VALUES
(1, 0, '工作台', 'dashboard', 'MENU', '/dashboard', 'dashboard/index'),
(2, 0, '组织管理', 'organization', 'MENU', '/organization', 'organization/index'),
(3, 0, '员工管理', 'employee:list', 'MENU', '/organization/employees', 'organization/employee/index'),
(4, 0, '权限管理', 'permission:manage', 'MENU', '/system/permissions', 'system/permission/index'),
(5, 0, '我的审批', 'approval:mine', 'MENU', '/approvals/my', 'approval/my'),
(6, 0, '审批管理', 'approval:manage', 'MENU', '/approvals', 'approval/index'),
(7, 0, '我的考勤', 'attendance:mine', 'MENU', '/attendance/my', 'attendance/my'),
(8, 0, '考勤管理', 'attendance:manage', 'MENU', '/attendance', 'attendance/index'),
(9, 0, '公告通知', 'notice:read', 'MENU', '/notices', 'notice/read'),
(10, 0, '公告管理', 'notice:manage', 'MENU', '/notices/manage', 'notice/index'),
(11, 0, '会议室预订', 'meeting:booking', 'MENU', '/meetings/bookings', 'meeting/booking'),
(12, 0, '会议室维护', 'meeting:manage', 'MENU', '/meetings', 'meeting/index'),
(13, 0, '我的文件', 'file:mine', 'MENU', '/files/my', 'file/my'),
(14, 0, '文件管理', 'file:manage', 'MENU', '/files', 'file/index'),
(15, 0, '资产管理', 'asset:manage', 'MENU', '/assets', 'asset/index'),
(16, 0, '报表统计', 'report:view', 'MENU', '/reports', 'report/index'),
(17, 0, '系统配置', 'system:config', 'MENU', '/system/configs', 'system/config/index'),
(18, 0, '操作日志', 'system:operation-log', 'MENU', '/system/logs/operations', 'system/operation-log/index'),
(19, 0, '登录日志', 'system:login-log', 'MENU', '/system/logs/logins', 'system/login-log/index'),
(20, 0, '我的资产', 'asset:mine', 'MENU', '/assets/my', 'asset/my');

INSERT INTO sys_user_role (user_id, role_id) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4);

INSERT INTO sys_role_menu (role_id, menu_id)
SELECT 1, id FROM sys_menu;

INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(2, 1), (2, 2), (2, 3), (2, 6), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), (2, 16),
(3, 1), (3, 5), (3, 6), (3, 7), (3, 9), (3, 11), (3, 13), (3, 16),
(4, 1), (4, 5), (4, 7), (4, 9), (4, 11), (4, 13), (4, 20);

INSERT INTO approval_type (id, type_name, type_code, form_schema, flow_config, status) VALUES
(1, '请假申请', 'LEAVE', JSON_OBJECT('fields', JSON_ARRAY('startTime', 'endTime', 'reason')), JSON_OBJECT('approvers', JSON_ARRAY(2)), 'ACTIVE'),
(2, '报销申请', 'REIMBURSEMENT', JSON_OBJECT('fields', JSON_ARRAY('amount', 'reason')), JSON_OBJECT('approvers', JSON_ARRAY(3)), 'ACTIVE');

INSERT INTO approval_instance (id, instance_no, type_id, applicant_id, title, form_data, status, submitted_at) VALUES
(1, 'AP202605130001', 1, 4, '王研发请假申请', JSON_OBJECT('startTime', '2026-05-14 09:00:00', 'endTime', '2026-05-14 18:00:00', 'reason', '个人事务'), 'PROCESSING', NOW()),
(2, 'AP202605130002', 2, 4, '王研发差旅报销', JSON_OBJECT('amount', 860.5, 'reason', '客户现场支持交通住宿'), 'APPROVED', '2026-05-12 09:20:00'),
(3, 'AP202605130003', 1, 2, '张人事调休申请', JSON_OBJECT('startTime', '2026-05-15 14:00:00', 'endTime', '2026-05-15 18:00:00', 'reason', '加班调休'), 'REJECTED', '2026-05-12 10:10:00');

INSERT INTO approval_task (id, instance_id, node_name, approver_id, status) VALUES
(1, 1, '部门审批', 2, 'PENDING'),
(2, 2, '财务审批', 3, 'APPROVED'),
(3, 3, '总经理审批', 1, 'REJECTED');

INSERT INTO approval_record (instance_id, task_id, operator_id, action, comment, operated_at) VALUES
(1, NULL, 4, 'SUBMIT', '提交请假申请', NOW()),
(2, NULL, 4, 'SUBMIT', '提交报销申请', '2026-05-12 09:20:00'),
(2, 2, 3, 'APPROVE', '票据齐全，同意报销', '2026-05-12 15:30:00'),
(3, NULL, 2, 'SUBMIT', '提交调休申请', '2026-05-12 10:10:00'),
(3, 3, 1, 'REJECT', '当日有重要会议，暂不批准', '2026-05-12 16:10:00');

INSERT INTO attendance_rule (id, rule_name, work_days, work_start_time, work_end_time, dept_scope, status) VALUES
(1, '默认考勤规则', '1,2,3,4,5', '09:00:00', '18:00:00', JSON_ARRAY(1, 2, 3, 4), 'ACTIVE');

INSERT INTO attendance_clock_record (employee_id, clock_date, clock_time, clock_type) VALUES
(4, '2026-05-13', '2026-05-13 08:55:00', 'ON_DUTY'),
(4, '2026-05-13', '2026-05-13 18:05:00', 'OFF_DUTY'),
(2, '2026-05-13', '2026-05-13 09:18:00', 'ON_DUTY'),
(2, '2026-05-13', '2026-05-13 18:12:00', 'OFF_DUTY'),
(3, '2026-05-13', '2026-05-13 08:50:00', 'ON_DUTY'),
(3, '2026-05-13', '2026-05-13 17:35:00', 'OFF_DUTY');

INSERT INTO attendance_daily (employee_id, dept_id, attendance_date, on_duty_time, off_duty_time, status) VALUES
(4, 4, '2026-05-13', '2026-05-13 08:55:00', '2026-05-13 18:05:00', 'NORMAL'),
(2, 2, '2026-05-13', '2026-05-13 09:18:00', '2026-05-13 18:12:00', 'LATE'),
(3, 3, '2026-05-13', '2026-05-13 08:50:00', '2026-05-13 17:35:00', 'EARLY_LEAVE'),
(4, 4, '2026-05-12', '2026-05-12 08:58:00', '2026-05-12 18:02:00', 'NORMAL');

INSERT INTO notice_announcement (id, title, notice_type, content, status, publish_at, created_by) VALUES
(1, '五一节后办公通知', '公司通知', '请各部门按要求完成本周工作计划。', 'PUBLISHED', NOW(), 2),
(2, '技术部周会安排', '部门通知', '技术部本周五下午进行项目复盘，请相关同事准时参加。', 'PUBLISHED', '2026-05-13 09:00:00', 2),
(3, '端午福利发放说明', '公司通知', '端午福利发放方案待确认后发布。', 'DRAFT', NULL, 2);

INSERT INTO notice_scope (notice_id, scope_type, scope_id) VALUES
(1, 'ALL', NULL),
(2, 'DEPT', 4),
(3, 'ALL', NULL);

INSERT INTO notice_read_record (notice_id, employee_id, read_at, confirmed_at) VALUES
(1, 4, NOW(), NOW()),
(1, 2, NOW(), NULL),
(2, 4, NOW(), NOW());

INSERT INTO meeting_room (id, room_name, room_code, location, capacity, equipment, status) VALUES
(1, '第一会议室', 'MR001', '3楼东侧', 12, '投影仪;白板', 'ACTIVE'),
(2, '第二会议室', 'MR002', '3楼西侧', 8, '电视;视频设备', 'ACTIVE');

INSERT INTO meeting_booking (id, room_id, organizer_id, subject, start_time, end_time, status) VALUES
(1, 1, 4, '技术方案评审', '2026-05-14 10:00:00', '2026-05-14 11:00:00', 'BOOKED'),
(2, 2, 2, '行政制度宣导', '2026-05-14 14:00:00', '2026-05-14 15:00:00', 'BOOKED'),
(3, 1, 3, '预算沟通会', '2026-05-15 09:30:00', '2026-05-15 10:30:00', 'CANCELLED');

INSERT INTO meeting_participant (booking_id, employee_id) VALUES
(1, 2),
(1, 4),
(2, 1),
(2, 2),
(2, 4),
(3, 1),
(3, 3);

INSERT INTO file_folder (id, parent_id, folder_name, owner_id, status) VALUES
(1, 0, '公司制度', 2, 'ACTIVE'),
(2, 0, '项目资料', 4, 'ACTIVE');

INSERT INTO file_info (id, folder_id, file_name, file_size, storage_path, owner_id, status) VALUES
(1, 1, '员工手册.pdf', 102400, '/uploads/docs/employee-handbook.pdf', 2, 'ACTIVE'),
(2, 2, '办公系统接口说明.docx', 204800, '/uploads/project/api-design.docx', 4, 'ACTIVE'),
(3, 2, '会议纪要-技术方案评审.md', 16384, '/uploads/project/meeting-review.md', 4, 'ACTIVE');

INSERT INTO file_version (file_id, version_no, storage_path, uploaded_by, uploaded_at) VALUES
(1, 1, '/uploads/docs/employee-handbook-v1.pdf', 2, NOW()),
(2, 1, '/uploads/project/api-design-v1.docx', 4, NOW()),
(3, 1, '/uploads/project/meeting-review-v1.md', 4, NOW());

INSERT INTO file_permission (target_type, target_id, subject_type, subject_id, permission_type) VALUES
('FOLDER', 1, 'DEPT', 1, 'READ'),
('FILE', 1, 'ROLE', 4, 'READ'),
('FOLDER', 2, 'DEPT', 4, 'READ'),
('FILE', 2, 'ROLE', 1, 'WRITE'),
('FILE', 3, 'ROLE', 4, 'READ');

INSERT INTO asset_info (id, asset_no, asset_name, asset_type, status, responsible_employee_id, dept_id) VALUES
(1, 'AS2026001', 'ThinkPad 笔记本', '电脑', 'IN_USE', 4, 4),
(2, 'AS2026002', '会议室投影仪', '办公设备', 'IDLE', NULL, 2),
(3, 'AS2026003', 'Dell 显示器', '电脑配件', 'IN_USE', 4, 4),
(4, 'AS2026004', '财务凭证打印机', '办公设备', 'IN_USE', 3, 3),
(5, 'AS2026005', '备用 MacBook', '电脑', 'REPAIRING', 2, 2),
(6, 'AS2026006', '旧款扫描仪', '办公设备', 'SCRAPPED', NULL, 2);

INSERT INTO asset_operation_record (asset_id, operation_type, before_status, after_status, employee_id, operated_by, operated_at) VALUES
(1, 'ALLOCATE', 'IDLE', 'IN_USE', 4, 2, NOW()),
(3, 'ALLOCATE', 'IDLE', 'IN_USE', 4, 2, '2026-05-10 10:00:00'),
(4, 'ALLOCATE', 'IDLE', 'IN_USE', 3, 2, '2026-05-10 11:00:00'),
(5, 'REPAIR', 'IN_USE', 'REPAIRING', 2, 2, '2026-05-12 16:00:00'),
(6, 'SCRAP', 'IDLE', 'SCRAPPED', NULL, 2, '2026-05-11 09:30:00');

INSERT INTO asset_check (id, check_no, check_name, dept_id, status) VALUES
(1, 'CK202605001', '5月办公资产盘点', 4, 'PROCESSING'),
(2, 'CK202605002', '财务部打印设备盘点', 3, 'COMPLETED');

INSERT INTO asset_check_detail (check_id, asset_id, actual_status, result, checked_by) VALUES
(1, 1, 'IN_USE', 'NORMAL', 2),
(1, 3, 'IN_USE', 'NORMAL', 2),
(2, 4, 'IN_USE', 'NORMAL', 2);

INSERT INTO sys_dict_type (id, dict_name, dict_code, status) VALUES
(1, '通用状态', 'common_status', 'ACTIVE'),
(2, '审批状态', 'approval_status', 'ACTIVE'),
(3, '资产状态', 'asset_status', 'ACTIVE');

INSERT INTO sys_dict_item (dict_type_id, item_label, item_value, sort_order, status) VALUES
(1, '启用', 'ACTIVE', 1, 'ACTIVE'),
(1, '停用', 'DISABLED', 2, 'ACTIVE'),
(2, '审批中', 'PROCESSING', 1, 'ACTIVE'),
(2, '已通过', 'APPROVED', 2, 'ACTIVE'),
(3, '闲置', 'IDLE', 1, 'ACTIVE'),
(3, '使用中', 'IN_USE', 2, 'ACTIVE');

INSERT INTO sys_config (config_key, config_value, config_name) VALUES
('system.name', '办公管理系统', '系统名称'),
('file.maxSizeMb', '50', '文件上传大小限制');

INSERT INTO sys_operation_log (user_id, employee_id, module_name, operation_type, operated_at) VALUES
(1, 1, '系统初始化', 'INIT', NOW());

INSERT INTO sys_login_log (username, user_id, login_result, logged_at) VALUES
('admin', 1, 'SUCCESS', NOW()),
('hr', 2, 'SUCCESS', '2026-05-13 09:05:00'),
('finance', 3, 'SUCCESS', '2026-05-13 09:10:00'),
('unknown', NULL, 'FAIL', '2026-05-13 09:12:00');

INSERT INTO sys_todo (employee_id, title, biz_type, biz_id, priority, status) VALUES
(2, '待审批：王研发请假申请', 'APPROVAL', 1, 'NORMAL', 'PENDING'),
(3, '待审批：王研发差旅报销', 'APPROVAL', 2, 'HIGH', 'DONE'),
(4, '请确认公司公告', 'NOTICE', 1, 'LOW', 'DONE'),
(4, '查看技术部周会安排', 'NOTICE', 2, 'NORMAL', 'PENDING'),
(2, '处理备用 MacBook 维修进度', 'ASSET', 5, 'NORMAL', 'PENDING');
