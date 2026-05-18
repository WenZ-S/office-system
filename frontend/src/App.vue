<!-- 前端主线组件：从这里看登录态、权限菜单、各业务页签和弹窗流转；具体 API 在 src/api 目录。 -->
<script setup>
// 阅读顺序建议：先看认证状态和 permissions/viewMenus，再看 load*Page 数据加载函数，最后看模板里的 activeView 分支和弹窗表单。
import { computed, onMounted, reactive, ref } from 'vue'
import { changePasswordApi, getMeApi, loginApi, logoutApi } from './api/auth'
import {
  approveApprovalApi,
  createApprovalTypeApi,
  deleteApprovalTypeApi,
  getApprovalDetailApi,
  getApprovalTypesApi,
  getApprovalsApi,
  getMyApprovalsApi,
  getTodoApprovalsApi,
  rejectApprovalApi,
  submitApprovalApi,
  transferApprovalApi,
  updateApprovalTypeApi,
  withdrawApprovalApi
} from './api/approvals'
import {
  assignAssetApi,
  createAssetApi,
  createAssetCheckApi,
  getAssetChecksApi,
  getAssetDetailApi,
  getAssetsApi,
  getMyAssetsApi,
  repairAssetApi,
  returnAssetApi,
  scrapAssetApi,
  submitAssetCheckDetailsApi,
  updateAssetApi
} from './api/assets'
import {
  clockApi,
  correctAttendanceDailyApi,
  getAttendanceDailyApi,
  getAttendanceRulesApi,
  getMyAttendanceApi,
  saveAttendanceRuleApi
} from './api/attendance'
import { doneTodoApi, getDashboardOverviewApi, getTodosApi } from './api/dashboard'
import {
  createEmployeeApi,
  exportEmployeesApi,
  getEmployeesApi,
  importEmployeesApi,
  resignEmployeeApi,
  updateEmployeeApi
} from './api/employees'
import {
  createFolderApi,
  deleteFileApi,
  downloadFileApi,
  getFilesApi,
  getFolderTreeApi,
  saveFilePermissionsApi,
  uploadFileApi
} from './api/files'
import { clearToken, getToken, setToken } from './api/http'
import {
  cancelMeetingBookingApi,
  createMeetingBookingApi,
  createMeetingRoomApi,
  deleteMeetingRoomApi,
  getMeetingBookingsCalendarApi,
  getMeetingRoomsApi,
  updateMeetingRoomApi
} from './api/meetings'
import {
  createDepartmentApi,
  createPositionApi,
  deleteDepartmentApi,
  deletePositionApi,
  getDepartmentTreeApi,
  getPositionsApi,
  updateDepartmentApi,
  updatePositionApi
} from './api/organization'
import {
  createNoticeApi,
  deleteNoticeApi,
  getNoticeDetailApi,
  getNoticesApi,
  readNoticeApi,
  updateNoticeApi
} from './api/notices'
import {
  assignRoleMenusApi,
  assignUserRolesApi,
  createRoleApi,
  createUserApi,
  deleteRoleApi,
  getMenuTreeApi,
  getRolesApi,
  getUnboundEmployeesApi,
  getUsersApi,
  resetUserPasswordApi,
  updateRoleApi,
  updateUserApi
} from './api/permissions'
import { getApprovalStatsApi, getAssetStatsApi, getAttendanceStatsApi, getEmployeeStatsApi } from './api/reports'
import {
  getConfigsApi,
  getDictItemsApi,
  getDictTypesApi,
  getLoginLogsApi,
  getOperationLogsApi,
  saveDictItemApi,
  updateConfigApi
} from './api/system'

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const activeView = ref('dashboard')
const authToken = ref(getToken())
const user = ref(null)
const roles = ref([])
const permissions = ref([])
const overview = ref(null)
const todos = ref([])
const total = ref(0)
const todoStatus = ref('PENDING')
const departmentTree = ref([])
const flatDepartments = ref([])
const selectedDeptId = ref('')
const positions = ref([])
const positionTotal = ref(0)
const employees = ref([])
const employeeTotal = ref(0)
const sysUsers = ref([])
const sysUserTotal = ref(0)
const unboundEmployees = ref([])
const unboundEmployeeTotal = ref(0)
const sysRoles = ref([])
const sysRoleTotal = ref(0)
const menuTree = ref([])
const approvalTypes = ref([])
const approvalTypeTotal = ref(0)
const approvals = ref([])
const approvalTotal = ref(0)
const approvalDetail = ref(null)
const attendanceRules = ref([])
const attendanceRuleTotal = ref(0)
const myAttendance = ref([])
const attendanceDaily = ref([])
const attendanceDailyTotal = ref(0)
const notices = ref([])
const noticeTotal = ref(0)
const noticeDetail = ref(null)
const meetingRooms = ref([])
const meetingRoomTotal = ref(0)
const meetingBookings = ref([])
const folderTree = ref([])
const flatFolders = ref([])
const files = ref([])
const fileTotal = ref(0)
const assets = ref([])
const assetTotal = ref(0)
const myAssets = ref([])
const myAssetTotal = ref(0)
const assetDetail = ref(null)
const assetChecks = ref([])
const assetCheckTotal = ref(0)
const employeeStats = ref(null)
const attendanceStats = ref(null)
const approvalStats = ref(null)
const assetStats = ref(null)
const dictTypes = ref([])
const dictTypeTotal = ref(0)
const dictItems = ref([])
const configs = ref([])
const operationLogs = ref([])
const operationLogTotal = ref(0)
const loginLogs = ref([])
const loginLogTotal = ref(0)
const editingDepartmentId = ref(null)
const editingPositionId = ref(null)
const editingEmployeeId = ref(null)
const editingUserId = ref(null)
const editingRoleId = ref(null)
const editingApprovalTypeId = ref(null)
const editingNoticeId = ref(null)
const editingMeetingRoomId = ref(null)
const editingAssetId = ref(null)
const departmentDialogOpen = ref(false)
const positionDialogOpen = ref(false)
const employeeDialogOpen = ref(false)
const profileDialogOpen = ref(false)
const userDialogOpen = ref(false)
const roleDialogOpen = ref(false)
const approvalTypeDialogOpen = ref(false)
const approvalSubmitDialogOpen = ref(false)
const attendanceRuleDialogOpen = ref(false)
const noticeDialogOpen = ref(false)
const meetingRoomDialogOpen = ref(false)
const meetingBookingDialogOpen = ref(false)
const folderDialogOpen = ref(false)
const filePermissionDialogOpen = ref(false)
const dictItemDialogOpen = ref(false)
const configDialogOpen = ref(false)
const assetDialogOpen = ref(false)
const assetActionDialogOpen = ref(false)
const assetCheckDialogOpen = ref(false)
const assetCheckDetailDialogOpen = ref(false)
const assetDetailDialogOpen = ref(false)
const detailDialogOpen = ref(false)
const detailDialogTitle = ref('')
const detailDialogData = ref(null)
const confirmDialogOpen = ref(false)
const confirmDialogTitle = ref('')
const confirmDialogMessage = ref('')
let confirmDialogResolver = null
const alertDialogOpen = ref(false)
const alertDialogTitle = ref('')
const alertDialogMessage = ref('')
const promptDialogOpen = ref(false)
const promptDialogTitle = ref('')
const promptDialogFields = ref([])
let promptDialogResolver = null
const employeeFilter = reactive({
  keyword: '',
  deptId: '',
  status: ''
})
const userFilter = reactive({ keyword: '', status: '' })
const roleFilter = reactive({ keyword: '', status: '' })
const approvalTypeFilter = reactive({ keyword: '', status: '' })
const approvalFilter = reactive({ typeId: '', status: '', applicantId: '', startDate: '', endDate: '' })
const attendanceFilter = reactive({ deptId: '', employeeId: '', startDate: '', endDate: '' })
const noticeFilter = reactive({ keyword: '', status: '', noticeType: '' })
const meetingRoomFilter = reactive({ keyword: '', status: '' })
const meetingCalendarFilter = reactive({
  roomId: '',
  startDate: new Date().toISOString().slice(0, 10),
  endDate: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10)
})
const fileFilter = reactive({ folderId: '', keyword: '' })
const assetFilter = reactive({ keyword: '', assetType: '', status: '', deptId: '' })
const myAssetFilter = reactive({ status: '' })
const assetCheckFilter = reactive({ deptId: '', status: '' })
const reportFilter = reactive({
  deptId: '',
  month: new Date().toISOString().slice(0, 7),
  startDate: '',
  endDate: '',
  typeId: '',
  assetType: ''
})
const systemFilter = reactive({
  dictKeyword: '',
  dictStatus: '',
  selectedDictTypeId: '',
  configKeyword: '',
  moduleName: '',
  operationType: '',
  username: '',
  loginResult: '',
  startDate: '',
  endDate: ''
})

const loginForm = reactive({
  username: '',
  password: ''
})

const passwordForm = reactive({
  oldPassword: '',
  newPassword: ''
})

const departmentForm = reactive({
  parentId: 0,
  deptName: '',
  deptCode: '',
  leaderId: '',
  status: 'ACTIVE'
})

const positionForm = reactive({
  deptId: '',
  positionName: '',
  positionCode: '',
  status: 'ACTIVE'
})

const employeeForm = reactive({
  employeeNo: '',
  realName: '',
  mobile: '',
  email: '',
  deptId: '',
  positionId: '',
  entryDate: '',
  status: 'ACTIVE'
})
const userForm = reactive({
  employeeId: '',
  username: '',
  password: '123456',
  status: 'ACTIVE',
  roleIds: []
})
const roleForm = reactive({
  roleName: '',
  roleCode: '',
  dataScope: 'SELF',
  status: 'ACTIVE',
  menuIds: []
})
const approvalTypeForm = reactive({
  typeName: '',
  typeCode: '',
  fieldKeys: [],
  approverId: '',
  status: 'ACTIVE'
})
const approvalForm = reactive({
  typeId: '',
  title: '',
  formData: {}
})
const attendanceRuleForm = reactive({
  ruleName: '默认考勤规则',
  workDays: '1,2,3,4,5',
  workStartTime: '09:00',
  workEndTime: '18:00',
  deptScopeIds: [],
  status: 'ACTIVE'
})
const myAttendanceMonth = ref(new Date().toISOString().slice(0, 7))
const noticeForm = reactive({
  title: '',
  noticeType: '公司通知',
  content: '',
  scopeMode: 'ALL',
  scopeDeptIds: [],
  publishAt: '',
  status: 'DRAFT'
})
const meetingRoomForm = reactive({
  roomName: '',
  roomCode: '',
  location: '',
  capacity: 8,
  equipment: '',
  status: 'ACTIVE'
})
const meetingBookingForm = reactive({
  roomId: '',
  subject: '',
  startTime: '',
  endTime: '',
  participantIds: []
})
const folderForm = reactive({
  parentId: 0,
  folderName: ''
})
const filePermissionForm = reactive({
  fileId: '',
  roleIds: []
})
const assetForm = reactive({
  assetNo: '',
  assetName: '',
  assetType: '电脑',
  status: 'IDLE',
  deptId: '',
  responsibleEmployeeId: ''
})
const assetCheckForm = reactive({
  checkName: '',
  deptId: ''
})
const assetCheckDetailForm = reactive({
  checkId: '',
  checkNo: '',
  checkName: '',
  deptId: '',
  details: []
})

const approvalFieldOptions = [
  { key: 'startTime', label: '开始时间', description: '请假、出差、加班等开始时间' },
  { key: 'endTime', label: '结束时间', description: '请假、出差、加班等结束时间' },
  { key: 'amount', label: '金额', description: '报销、采购、付款等金额' },
  { key: 'reason', label: '事由说明', description: '申请原因、用途或说明' },
  { key: 'remark', label: '备注', description: '补充说明或特殊要求' },
  { key: 'attachment', label: '附件', description: '票据、证明或相关材料' }
]
const assetActionForm = reactive({
  action: '',
  assetId: '',
  assetName: '',
  employeeId: '',
  deptId: '',
  reason: ''
})
const dictItemForm = reactive({
  itemLabel: '',
  itemValue: '',
  sortOrder: 0,
  status: 'ACTIVE'
})
const configForm = reactive({
  id: '',
  configValue: ''
})

const isLoggedIn = computed(() => Boolean(authToken.value && user.value))
const viewMenus = [
  { view: 'dashboard', title: '工作台', codes: ['dashboard'] },
  { view: 'organization', title: '组织管理', codes: ['organization'] },
  { view: 'employees', title: '员工管理', codes: ['employee:list'] },
  { view: 'permissions', title: '权限管理', codes: ['permission:manage'] },
  { view: 'approvals', title: '审批中心', codes: ['approval:mine', 'approval:manage'] },
  { view: 'attendance', title: '考勤中心', codes: ['attendance:mine', 'attendance:manage'] },
  { view: 'notices', title: '公告通知', codes: ['notice:read', 'notice:manage'] },
  { view: 'meetings', title: '会议室', codes: ['meeting:booking', 'meeting:manage'] },
  { view: 'files', title: '文件中心', codes: ['file:mine', 'file:manage'] },
  { view: 'assets', title: '资产管理', codes: ['asset:mine', 'asset:manage'] },
  { view: 'reports', title: '报表统计', codes: ['report:view'] },
  { view: 'system', title: '系统管理', codes: ['system:config', 'system:operation-log', 'system:login-log'] }
]
const permissionCodes = computed(() => new Set(permissions.value.map((permission) => permission.menuCode)))
const roleCodes = computed(() => new Set(roles.value.map((role) => role.roleCode)))
const visibleMenus = computed(() =>
  roleCodes.value.has('ADMIN')
    ? viewMenus
    : viewMenus.filter((menu) => menu.codes.some((code) => permissionCodes.value.has(code)))
)
const hasPermission = (code) => roleCodes.value.has('ADMIN') || permissionCodes.value.has(code)
const canManageApprovals = computed(() => hasPermission('approval:manage'))
const canManageOrganization = computed(() => hasPermission('organization'))
const canManageAttendance = computed(() => hasPermission('attendance:manage'))
const canManageNotices = computed(() => hasPermission('notice:manage'))
const canManageMeetings = computed(() => hasPermission('meeting:manage'))
const canManageFiles = computed(() => hasPermission('file:manage'))
const canManageAssets = computed(() => hasPermission('asset:manage'))
const canViewReports = computed(() => hasPermission('report:view'))
const canManageSystem = computed(() => hasPermission('system:config'))
const pageTitle = computed(() => {
  return viewMenus.find((menu) => menu.view === activeView.value)?.title || '工作台'
})
const availablePositions = computed(() => {
  if (!employeeForm.deptId) return positions.value
  return positions.value.filter((position) => String(position.deptId) === String(employeeForm.deptId))
})
const departmentNameMap = computed(() => {
  return new Map(flatDepartments.value.map((department) => [department.id, department.deptName]))
})
const employeeDeptRows = computed(() => employeeStats.value?.byDept || employeeStats.value?.by_dept || [])
const attendanceStatusRows = computed(() => attendanceStats.value?.byStatus || attendanceStats.value?.by_status || [])
const approvalStatusRows = computed(() => approvalStats.value?.byStatus || approvalStats.value?.by_status || [])
const assetStatusRows = computed(() => assetStats.value?.byStatus || assetStats.value?.by_status || [])
const menuSummary = computed(() => {
  const roots = menuTree.value.length
  const children = menuTree.value.reduce((count, menu) => count + (menu.children?.length || 0), 0)
  return { roots, total: roots + children }
})
const selectedApprovalType = computed(() => {
  return approvalTypes.value.find((type) => String(type.id) === String(approvalForm.typeId)) || null
})
const selectedApprovalFields = computed(() => {
  return normalizeApprovalFieldKeys(selectedApprovalType.value?.formSchema)
    .map((key) => approvalFieldOptions.find((option) => option.key === key))
    .filter(Boolean)
})

const statusTextMap = {
  ACTIVE: '启用',
  DISABLED: '停用',
  DRAFT: '草稿',
  PUBLISHED: '已发布',
  NORMAL: '正常',
  LATE: '迟到',
  EARLY_LEAVE: '早退',
  PROCESSING: '处理中',
  APPROVED: '已通过',
  REJECTED: '已拒绝',
  IN_USE: '在用',
  IDLE: '闲置',
  REPAIRING: '维修中',
  SCRAPPED: '已报废',
  COMPLETED: '已完成',
  ABNORMAL: '异常',
  MISSING: '盘亏',
  SUCCESS: '成功',
  FAIL: '失败',
  LOGOUT: '退出',
  INIT: '初始化'
}

function departmentName(deptId) {
  return departmentNameMap.value.get(Number(deptId)) || `部门 ${deptId}`
}

function roleNames(roleIds = []) {
  const names = roleIds
    .map((roleId) => sysRoles.value.find((role) => Number(role.id) === Number(roleId))?.roleName)
    .filter(Boolean)
  return names.length ? names.join('、') : '未分配'
}

function employeeName(employeeId) {
  const employee = employees.value.find((item) => Number(item.id) === Number(employeeId))
  return employee ? `${employee.realName}（${employee.employeeNo}）` : `员工 ${employeeId}`
}

function displayValue(value) {
  // 页面层不直接展示枚举编码，统一转换为中文业务文案。
  if (value === null || value === undefined || value === '') return '-'
  return statusTextMap[value] || value
}

function parseDateTime(value) {
  // 兼容后端返回的日期、空格分隔时间和 ISO 时间，统一交给浏览器 Date 解析。
  if (!value) return null
  const text = String(value).trim()
  const normalized = /^\d{4}-\d{2}-\d{2}$/.test(text)
    ? `${text}T00:00:00`
    : text.replace(' ', 'T')
  const date = new Date(normalized)
  return Number.isNaN(date.getTime()) ? null : date
}

function formatDateParts(value) {
  const date = parseDateTime(value)
  if (!date) return null
  const parts = new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).formatToParts(date)
  return {
    year: parts.find((part) => part.type === 'year')?.value || '',
    month: parts.find((part) => part.type === 'month')?.value || '',
    day: parts.find((part) => part.type === 'day')?.value || ''
  }
}

function formatTimeParts(value, withSeconds = false) {
  const date = parseDateTime(value)
  if (!date) return null
  const parts = new Intl.DateTimeFormat('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: withSeconds ? '2-digit' : undefined,
    hour12: false
  }).formatToParts(date)
  return {
    hour: parts.find((part) => part.type === 'hour')?.value || '',
    minute: parts.find((part) => part.type === 'minute')?.value || '',
    second: parts.find((part) => part.type === 'second')?.value || ''
  }
}

function formatDate(value) {
  const parts = formatDateParts(value)
  if (!parts) return '-'
  return `${parts.year}-${parts.month}-${parts.day}`
}

function formatDateTime(value, withSeconds = false) {
  const dateParts = formatDateParts(value)
  const timeParts = formatTimeParts(value, withSeconds)
  if (!dateParts || !timeParts) return '-'
  const timeText = withSeconds
    ? `${timeParts.hour}:${timeParts.minute}:${timeParts.second}`
    : `${timeParts.hour}:${timeParts.minute}`
  return `${dateParts.year}-${dateParts.month}-${dateParts.day} ${timeText}`
}

function formatShortDateTime(value) {
  const dateParts = formatDateParts(value)
  const timeParts = formatTimeParts(value)
  if (!dateParts || !timeParts) return '未发布'
  return `${dateParts.month}-${dateParts.day} ${timeParts.hour}:${timeParts.minute}`
}

function formatClock(value) {
  if (!value) return '-'
  return String(value).slice(0, 5)
}

function calcRate(part, total) {
  const totalValue = Number(total || 0)
  if (!totalValue) return '0%'
  return `${Math.round((Number(part || 0) / totalValue) * 100)}%`
}

function findMenuByCode(code) {
  for (const menu of menuTree.value) {
    if (menu.menuCode === code) return menu
    const child = (menu.children || []).find((item) => item.menuCode === code)
    if (child) return child
  }
  return null
}

function syncRoleMenuSelection(roleCode) {
  const selected = []
  const rolePermissionMap = {
    ADMIN: ['dashboard', 'organization', 'employee:list', 'permission:manage', 'approval:mine', 'approval:manage', 'attendance:mine', 'attendance:manage', 'notice:read', 'notice:manage', 'meeting:booking', 'meeting:manage', 'file:mine', 'file:manage', 'asset:mine', 'asset:manage', 'report:view', 'system:config', 'system:operation-log', 'system:login-log'],
    HR_ADMIN: ['dashboard', 'organization', 'employee:list', 'approval:mine', 'approval:manage', 'attendance:mine', 'attendance:manage', 'notice:read', 'notice:manage', 'meeting:booking', 'meeting:manage', 'file:mine', 'file:manage', 'asset:mine', 'asset:manage', 'report:view'],
    FINANCE: ['dashboard', 'approval:mine', 'approval:manage', 'attendance:mine', 'notice:read', 'meeting:booking', 'file:mine', 'report:view'],
    EMPLOYEE: ['dashboard', 'approval:mine', 'attendance:mine', 'notice:read', 'meeting:booking', 'file:mine', 'asset:mine']
  }
  ;(rolePermissionMap[roleCode] || []).forEach((code) => {
    const menu = findMenuByCode(code)
    if (menu) selected.push(menu.id)
  })
  roleForm.menuIds = selected
}

function isPermissionError(error) {
  const message = error?.message || ''
  return error?.status === 403 || /权限|无权|禁止访问|forbidden/i.test(message)
}

function openAlertDialog(title, message) {
  alertDialogTitle.value = title
  alertDialogMessage.value = message
  alertDialogOpen.value = true
}

function closeAlertDialog() {
  alertDialogOpen.value = false
}

function showError(error) {
  const message = error?.message || '操作失败'
  successMessage.value = ''
  if (isPermissionError(error)) {
    errorMessage.value = ''
    openAlertDialog(
      '权限不足',
      /无访问权限|权限不足|forbidden/i.test(message)
        ? '当前账号没有执行该操作的权限，请联系管理员开通后再试。'
        : message
    )
    return
  }
  errorMessage.value = message
}

function showSuccess(message) {
  successMessage.value = message
  errorMessage.value = ''
}

function openDetailDialog(title, data) {
  detailDialogTitle.value = title
  detailDialogData.value = data
  detailDialogOpen.value = true
}

function requestConfirm(title, message) {
  confirmDialogTitle.value = title
  confirmDialogMessage.value = message
  confirmDialogOpen.value = true
  return new Promise((resolve) => {
    confirmDialogResolver = resolve
  })
}

function resolveConfirm(value) {
  confirmDialogOpen.value = false
  confirmDialogResolver?.(value)
  confirmDialogResolver = null
}

function requestPrompt(title, fields) {
  promptDialogTitle.value = title
  promptDialogFields.value = fields.map((field) => ({ ...field }))
  promptDialogOpen.value = true
  return new Promise((resolve) => {
    promptDialogResolver = resolve
  })
}

function resolvePrompt(value) {
  promptDialogOpen.value = false
  promptDialogResolver?.(value ? Object.fromEntries(promptDialogFields.value.map((field) => [field.name, field.value])) : null)
  promptDialogResolver = null
}

async function loadCurrentUser() {
  const data = await getMeApi()
  user.value = data.userInfo
  roles.value = data.roles || []
  permissions.value = data.permissions || []
}

async function loadDashboard() {
  overview.value = await getDashboardOverviewApi()
}

async function loadTodos() {
  const data = await getTodosApi({
    page: 1,
    pageSize: 20,
    status: todoStatus.value
  })
  todos.value = data.todoList || []
  total.value = data.total || 0
}

async function refreshAll() {
  await loadCurrentUser()
  enterDefaultView()
  await Promise.all([loadDashboard(), loadTodos()])
}

function enterDefaultView() {
  const defaultView = visibleMenus.value.some((menu) => menu.view === 'dashboard')
    ? 'dashboard'
    : visibleMenus.value[0]?.view || 'dashboard'
  activeView.value = defaultView
}

function flattenDepartments(nodes, level = 0) {
  return nodes.flatMap((node) => [
    { ...node, level },
    ...flattenDepartments(node.children || [], level + 1)
  ])
}

async function loadDepartments() {
  const data = await getDepartmentTreeApi()
  departmentTree.value = data.departmentTree || []
  flatDepartments.value = flattenDepartments(departmentTree.value)
}

async function loadPositions() {
  const data = await getPositionsApi({
    page: 1,
    pageSize: 50,
    deptId: selectedDeptId.value
  })
  positions.value = data.positionList || []
  positionTotal.value = data.total || 0
}

async function loadOrganization() {
  await loadDepartments()
  await loadPositions()
}

async function loadEmployees() {
  const data = await getEmployeesApi({
    page: 1,
    pageSize: 50,
    keyword: employeeFilter.keyword,
    deptId: employeeFilter.deptId,
    status: employeeFilter.status
  })
  employees.value = data.employeeList || []
  employeeTotal.value = data.total || 0
}
async function loadPermissions() {
  const [usersData, rolesData, menusData] = await Promise.all([
    getUsersApi({ page: 1, pageSize: 50, keyword: userFilter.keyword, status: userFilter.status }),
    getRolesApi({ page: 1, pageSize: 50, keyword: roleFilter.keyword, status: roleFilter.status }),
    getMenuTreeApi()
  ])
  sysUsers.value = usersData.userList || []
  sysUserTotal.value = usersData.total || 0
  sysRoles.value = rolesData.roleList || []
  sysRoleTotal.value = rolesData.total || 0
  menuTree.value = menusData.menuTree || []
}

async function loadUnboundEmployees() {
  // 新增用户弹窗只需要“未开通账号”的员工，避免管理员手输员工 ID 时误选已绑定员工。
  // 这个接口的过滤规则在后端服务层兜底，前端列表只是提升操作体验。
  const data = await getUnboundEmployeesApi({ page: 1, pageSize: 100 })
  unboundEmployees.value = data.employeeList || []
  unboundEmployeeTotal.value = data.total || 0
}
async function loadApprovalTypes() {
  const data = await getApprovalTypesApi({
    page: 1,
    pageSize: 50,
    keyword: approvalTypeFilter.keyword,
    status: approvalTypeFilter.status
  })
  approvalTypes.value = data.typeList || []
  approvalTypeTotal.value = data.total || 0
}

async function loadApprovals() {
  const loader = canManageApprovals.value ? getApprovalsApi : getMyApprovalsApi
  const data = await loader({
    page: 1,
    pageSize: 50,
    typeId: approvalFilter.typeId,
    status: approvalFilter.status,
    applicantId: approvalFilter.applicantId,
    startDate: approvalFilter.startDate,
    endDate: approvalFilter.endDate
  })
  approvals.value = data.approvalList || []
  approvalTotal.value = data.total || 0
}

async function loadApprovalPage() {
  await Promise.all([loadApprovalTypes(), loadApprovals()])
  if (!canManageApprovals.value) {
    const todoData = await getTodoApprovalsApi({ page: 1, pageSize: 50 })
    const existingIds = new Set(approvals.value.map((approval) => approval.id))
    approvals.value = [
      ...todoData.approvalList.filter((approval) => !existingIds.has(approval.id)),
      ...approvals.value
    ]
    approvalTotal.value = approvals.value.length
  }
}

async function loadAttendancePage() {
  const myData = await getMyAttendanceApi({ month: myAttendanceMonth.value })
  myAttendance.value = myData.dailyList || []
  if (canManageAttendance.value) {
    const [rulesData, dailyData] = await Promise.all([
      loadDepartments(),
      ensureEmployeeOptions(),
      getAttendanceRulesApi({ page: 1, pageSize: 50 }),
      getAttendanceDailyApi({
        page: 1,
        pageSize: 50,
        deptId: attendanceFilter.deptId,
        employeeId: attendanceFilter.employeeId,
        startDate: attendanceFilter.startDate,
        endDate: attendanceFilter.endDate
      })
    ]).then((results) => [results[2], results[3]])
    attendanceRules.value = rulesData.ruleList || []
    attendanceRuleTotal.value = rulesData.total || 0
    attendanceDaily.value = dailyData.dailyList || []
    attendanceDailyTotal.value = dailyData.total || 0
  } else {
    attendanceRules.value = []
    attendanceRuleTotal.value = 0
    attendanceDaily.value = []
    attendanceDailyTotal.value = 0
  }
}
async function loadNoticePage() {
  const data = await getNoticesApi({
    page: 1,
    pageSize: 50,
    keyword: noticeFilter.keyword,
    status: noticeFilter.status,
    noticeType: noticeFilter.noticeType
  })
  notices.value = data.noticeList || []
  noticeTotal.value = data.total || 0
}
async function loadMeetingPage() {
  const [roomsData, bookingsData] = await Promise.all([
    getMeetingRoomsApi({
      page: 1,
      pageSize: 50,
      keyword: meetingRoomFilter.keyword,
      status: meetingRoomFilter.status
    }),
    getMeetingBookingsCalendarApi({
      roomId: meetingCalendarFilter.roomId,
      startDate: meetingCalendarFilter.startDate,
      endDate: meetingCalendarFilter.endDate
    })
  ])
  meetingRooms.value = roomsData.roomList || []
  meetingRoomTotal.value = roomsData.total || 0
  meetingBookings.value = bookingsData.bookingList || []
}
function flattenFolders(nodes, level = 0) {
  return nodes.flatMap((node) => [
    { ...node, level },
    ...flattenFolders(node.children || [], level + 1)
  ])
}

async function loadFilePage() {
  const [folderData, fileData] = await Promise.all([
    getFolderTreeApi(),
    getFilesApi({ folderId: fileFilter.folderId, keyword: fileFilter.keyword, page: 1, pageSize: 50 })
  ])
  folderTree.value = folderData.folderTree || []
  flatFolders.value = flattenFolders(folderTree.value)
  files.value = fileData.fileList || []
  fileTotal.value = fileData.total || 0
}
async function loadAssetPage() {
  const myAssetData = await getMyAssetsApi({ page: 1, pageSize: 50, status: myAssetFilter.status })
  myAssets.value = myAssetData.assetList || []
  myAssetTotal.value = myAssetData.total || 0
  if (canManageAssets.value) {
    const [assetData, checkData] = await Promise.all([
      getAssetsApi({ page: 1, pageSize: 50, ...assetFilter }),
      getAssetChecksApi({ page: 1, pageSize: 50, ...assetCheckFilter })
    ])
    assets.value = assetData.assetList || []
    assetTotal.value = assetData.total || 0
    assetChecks.value = checkData.checkList || []
    assetCheckTotal.value = checkData.total || 0
  } else {
    assets.value = []
    assetTotal.value = 0
    assetChecks.value = []
    assetCheckTotal.value = 0
  }
}
async function loadReportPage() {
  const [employeeData, attendanceData, approvalData, assetData] = await Promise.all([
    getEmployeeStatsApi({ deptId: reportFilter.deptId }),
    getAttendanceStatsApi({ deptId: reportFilter.deptId, month: reportFilter.month }),
    getApprovalStatsApi({
      startDate: reportFilter.startDate,
      endDate: reportFilter.endDate,
      typeId: reportFilter.typeId
    }),
    getAssetStatsApi({ deptId: reportFilter.deptId, assetType: reportFilter.assetType })
  ])
  employeeStats.value = employeeData
  attendanceStats.value = attendanceData
  approvalStats.value = approvalData
  assetStats.value = assetData
}
async function loadSystemPage() {
  const [dictData, configData, operationData, loginData] = await Promise.all([
    getDictTypesApi({ page: 1, pageSize: 50, keyword: systemFilter.dictKeyword, status: systemFilter.dictStatus }),
    getConfigsApi({ keyword: systemFilter.configKeyword }),
    getOperationLogsApi({
      page: 1,
      pageSize: 50,
      moduleName: systemFilter.moduleName,
      operationType: systemFilter.operationType,
      startDate: systemFilter.startDate,
      endDate: systemFilter.endDate
    }),
    getLoginLogsApi({
      page: 1,
      pageSize: 50,
      username: systemFilter.username,
      loginResult: systemFilter.loginResult,
      startDate: systemFilter.startDate,
      endDate: systemFilter.endDate
    })
  ])
  dictTypes.value = dictData.typeList || []
  dictTypeTotal.value = dictData.total || 0
  configs.value = configData.configList || []
  operationLogs.value = operationData.logList || []
  operationLogTotal.value = operationData.total || 0
  loginLogs.value = loginData.logList || []
  loginLogTotal.value = loginData.total || 0
}

async function switchView(view) {
  if (!visibleMenus.value.some((menu) => menu.view === view)) {
    activeView.value = visibleMenus.value[0]?.view || 'dashboard'
    return
  }
  activeView.value = view
  errorMessage.value = ''
  successMessage.value = ''
  if (view === 'organization' || view === 'employees') {
    loading.value = true
    try {
      await loadOrganization()
      if (view === 'employees') {
        await loadEmployees()
      }
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'permissions') {
    loading.value = true
    try {
      await loadPermissions()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'approvals') {
    loading.value = true
    try {
      await loadApprovalPage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'attendance') {
    loading.value = true
    try {
      await loadAttendancePage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'notices') {
    loading.value = true
    try {
      await loadNoticePage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'meetings') {
    loading.value = true
    try {
      await loadMeetingPage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'files') {
    loading.value = true
    try {
      await loadFilePage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'assets') {
    loading.value = true
    try {
      await loadAssetPage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'reports') {
    loading.value = true
    try {
      await loadReportPage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
  if (view === 'system') {
    loading.value = true
    try {
      await loadSystemPage()
    } catch (error) {
      showError(error)
    } finally {
      loading.value = false
    }
  }
}

async function handleLogin() {
  errorMessage.value = ''
  successMessage.value = ''
  if (!loginForm.username.trim()) {
    showError(new Error('请输入账号'))
    return
  }
  if (!loginForm.password.trim()) {
    showError(new Error('请输入密码'))
    return
  }

  loading.value = true
  try {
    const data = await loginApi(loginForm)
    setToken(data.token)
    authToken.value = data.token
    user.value = data.userInfo
    await Promise.all([loadCurrentUser(), loadDashboard(), loadTodos()])
    enterDefaultView()
    showSuccess('登录成功')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleLogout() {
  try {
    await logoutApi()
  } catch {
    // Token may already be invalid. Local logout should still continue.
  }
  clearToken()
  authToken.value = ''
  user.value = null
  roles.value = []
  permissions.value = []
  overview.value = null
  todos.value = []
  employees.value = []
  activeView.value = 'dashboard'
  showSuccess('已退出登录')
}

function openProfileDialog() {
  profileDialogOpen.value = true
}

function closeProfileDialog() {
  profileDialogOpen.value = false
}

async function handleChangePassword() {
  loading.value = true
  try {
    await changePasswordApi(passwordForm)
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    profileDialogOpen.value = false
    showSuccess('密码修改成功')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleDoneTodo(id) {
  loading.value = true
  try {
    await doneTodoApi(id)
    await Promise.all([loadDashboard(), loadTodos()])
    showSuccess('待办已完成')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleStatusChange() {
  loading.value = true
  try {
    await loadTodos()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetDepartmentForm() {
  editingDepartmentId.value = null
  departmentForm.parentId = 0
  departmentForm.deptName = ''
  departmentForm.deptCode = ''
  departmentForm.leaderId = ''
  departmentForm.status = 'ACTIVE'
}

function openCreateDepartmentDialog() {
  resetDepartmentForm()
  departmentDialogOpen.value = true
}

function editDepartment(dept) {
  editingDepartmentId.value = dept.id
  departmentForm.parentId = dept.parentId
  departmentForm.deptName = dept.deptName
  departmentForm.deptCode = dept.deptCode
  departmentForm.leaderId = dept.leaderId || ''
  departmentForm.status = dept.status
  departmentDialogOpen.value = true
}

async function saveDepartment() {
  loading.value = true
  try {
    const payload = {
      parentId: Number(departmentForm.parentId || 0),
      deptName: departmentForm.deptName,
      deptCode: departmentForm.deptCode,
      leaderId: departmentForm.leaderId ? Number(departmentForm.leaderId) : null,
      status: departmentForm.status
    }
    if (editingDepartmentId.value) {
      await updateDepartmentApi(editingDepartmentId.value, payload)
      showSuccess('部门已更新')
    } else {
      await createDepartmentApi(payload)
      showSuccess('部门已新增')
    }
    resetDepartmentForm()
    departmentDialogOpen.value = false
    await loadDepartments()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeDepartment(id) {
  if (!(await requestConfirm('删除部门', '确认删除该部门？'))) {
    return
  }
  loading.value = true
  try {
    await deleteDepartmentApi(id)
    await loadDepartments()
    showSuccess('部门已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetPositionForm() {
  editingPositionId.value = null
  positionForm.deptId = selectedDeptId.value || ''
  positionForm.positionName = ''
  positionForm.positionCode = ''
  positionForm.status = 'ACTIVE'
}

function openCreatePositionDialog() {
  resetPositionForm()
  positionDialogOpen.value = true
}

function editPosition(position) {
  editingPositionId.value = position.id
  positionForm.deptId = position.deptId
  positionForm.positionName = position.positionName
  positionForm.positionCode = position.positionCode
  positionForm.status = position.status
  positionDialogOpen.value = true
}

async function savePosition() {
  loading.value = true
  try {
    const payload = {
      deptId: Number(positionForm.deptId),
      positionName: positionForm.positionName,
      positionCode: positionForm.positionCode,
      status: positionForm.status
    }
    if (editingPositionId.value) {
      await updatePositionApi(editingPositionId.value, payload)
      showSuccess('岗位已更新')
    } else {
      await createPositionApi(payload)
      showSuccess('岗位已新增')
    }
    resetPositionForm()
    positionDialogOpen.value = false
    await loadPositions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removePosition(id) {
  if (!(await requestConfirm('删除岗位', '确认删除该岗位？'))) {
    return
  }
  loading.value = true
  try {
    await deletePositionApi(id)
    await loadPositions()
    showSuccess('岗位已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleDeptFilterChange() {
  loading.value = true
  try {
    resetPositionForm()
    await loadPositions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetEmployeeForm() {
  editingEmployeeId.value = null
  employeeForm.employeeNo = ''
  employeeForm.realName = ''
  employeeForm.mobile = ''
  employeeForm.email = ''
  employeeForm.deptId = ''
  employeeForm.positionId = ''
  employeeForm.entryDate = ''
  employeeForm.status = 'ACTIVE'
}

function openCreateEmployeeDialog() {
  resetEmployeeForm()
  employeeDialogOpen.value = true
}

function editEmployee(employee) {
  editingEmployeeId.value = employee.id
  employeeForm.employeeNo = employee.employeeNo
  employeeForm.realName = employee.realName
  employeeForm.mobile = employee.mobile
  employeeForm.email = employee.email || ''
  employeeForm.deptId = employee.deptId
  employeeForm.positionId = employee.positionId
  employeeForm.entryDate = employee.entryDate
  employeeForm.status = employee.employeeStatus
  employeeDialogOpen.value = true
}

async function saveEmployee() {
  loading.value = true
  try {
    const payload = {
      employeeNo: employeeForm.employeeNo,
      realName: employeeForm.realName,
      mobile: employeeForm.mobile,
      email: employeeForm.email || null,
      deptId: Number(employeeForm.deptId),
      positionId: Number(employeeForm.positionId),
      entryDate: employeeForm.entryDate,
      status: employeeForm.status
    }
    if (editingEmployeeId.value) {
      await updateEmployeeApi(editingEmployeeId.value, {
        realName: payload.realName,
        mobile: payload.mobile,
        email: payload.email,
        deptId: payload.deptId,
        positionId: payload.positionId,
        status: payload.status
      })
      showSuccess('员工已更新')
    } else {
      await createEmployeeApi(payload)
      showSuccess('员工已新增')
    }
    resetEmployeeForm()
    employeeDialogOpen.value = false
    await loadEmployees()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function resignEmployee(employee) {
  if (!(await requestConfirm('员工离职', `确认将 ${employee.realName} 办理离职？`))) {
    return
  }
  loading.value = true
  try {
    await resignEmployeeApi(employee.id, {
      leaveDate: new Date().toISOString().slice(0, 10)
    })
    await loadEmployees()
    showSuccess('已办理离职')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchEmployees() {
  loading.value = true
  try {
    await loadEmployees()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleImportEmployees(event) {
  const file = event.target.files?.[0]
  if (!file) return
  loading.value = true
  try {
    const result = await importEmployeesApi(file)
    await loadEmployees()
    showSuccess(`导入完成：成功 ${result.success} 条，失败 ${result.failed} 条`)
  } catch (error) {
    showError(error)
  } finally {
    event.target.value = ''
    loading.value = false
  }
}

async function handleExportEmployees() {
  loading.value = true
  try {
    const blob = await exportEmployeesApi(employeeFilter)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'employees.csv'
    link.click()
    window.URL.revokeObjectURL(url)
    showSuccess('员工数据已导出')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetUserForm() {
  editingUserId.value = null
  userForm.employeeId = ''
  userForm.username = ''
  userForm.password = '123456'
  userForm.status = 'ACTIVE'
  userForm.roleIds = []
}

async function openCreateUserDialog() {
  resetUserForm()
  loading.value = true
  try {
    await loadUnboundEmployees()
    userDialogOpen.value = true
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function editUser(row) {
  editingUserId.value = row.id
  userForm.employeeId = row.employeeId
  userForm.username = row.username
  userForm.status = row.status
  userForm.password = ''
  userForm.roleIds = [...(row.roleIds || [])]
  userDialogOpen.value = true
}

async function saveUser() {
  loading.value = true
  try {
    if (editingUserId.value) {
      await updateUserApi(editingUserId.value, { username: userForm.username, status: userForm.status })
      await assignUserRolesApi(editingUserId.value, { roleIds: userForm.roleIds.map(Number) })
      showSuccess('用户已更新')
    } else {
      if (!userForm.employeeId) {
        showError(new Error('请选择要开通账号的员工'))
        return
      }
      await createUserApi({
        employeeId: Number(userForm.employeeId),
        username: userForm.username,
        password: userForm.password,
        status: userForm.status,
        roleIds: userForm.roleIds.map(Number)
      })
      showSuccess('用户已创建')
    }
    resetUserForm()
    userDialogOpen.value = false
    await loadPermissions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function resetPassword(row) {
  const result = await requestPrompt('重置密码', [{ name: 'password', label: '新密码', value: '123456', type: 'password' }])
  if (!result?.password) return
  loading.value = true
  try {
    await resetUserPasswordApi(row.id, { password: result.password })
    showSuccess('密码已重置')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetRoleForm() {
  editingRoleId.value = null
  roleForm.roleName = ''
  roleForm.roleCode = ''
  roleForm.dataScope = 'SELF'
  roleForm.status = 'ACTIVE'
  roleForm.menuIds = []
}

function openCreateRoleDialog() {
  resetRoleForm()
  roleDialogOpen.value = true
}

function editRole(row) {
  editingRoleId.value = row.id
  roleForm.roleName = row.roleName
  roleForm.roleCode = row.roleCode
  roleForm.dataScope = row.dataScope
  roleForm.status = row.status
  syncRoleMenuSelection(row.roleCode)
  roleDialogOpen.value = true
}

function parseIds(value) {
  return value
    .split(',')
    .map((item) => Number(item.trim()))
    .filter(Boolean)
}

async function saveRole() {
  loading.value = true
  try {
    if (editingRoleId.value) {
      await updateRoleApi(editingRoleId.value, {
        roleName: roleForm.roleName,
        dataScope: roleForm.dataScope,
        status: roleForm.status
      })
      await assignRoleMenusApi(editingRoleId.value, { menuIds: roleForm.menuIds.map(Number) })
      showSuccess('角色已更新')
    } else {
      await createRoleApi({
        roleName: roleForm.roleName,
        roleCode: roleForm.roleCode,
        dataScope: roleForm.dataScope,
        status: roleForm.status
      })
      showSuccess('角色已新增')
    }
    resetRoleForm()
    roleDialogOpen.value = false
    await loadPermissions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeRole(id) {
  if (!(await requestConfirm('删除角色', '确认删除该角色？'))) return
  loading.value = true
  try {
    await deleteRoleApi(id)
    await loadPermissions()
    showSuccess('角色已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchPermissions() {
  loading.value = true
  try {
    await loadPermissions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function parseJson(text, fallback = {}) {
  try {
    return text ? JSON.parse(text) : fallback
  } catch {
    throw new Error('JSON 格式不正确')
  }
}

function normalizeApprovalFieldKeys(formSchema) {
  const fields = formSchema?.fields
  if (!Array.isArray(fields)) return []
  return fields
    .map((field) => (typeof field === 'string' ? field : field?.key))
    .filter((key) => approvalFieldOptions.some((option) => option.key === key))
}

function normalizeApprovalApproverId(flowConfig) {
  const approver = flowConfig?.approvers?.[0]
  return approver ? String(approver) : ''
}

function buildApprovalFormSchema() {
  return {
    fields: approvalTypeForm.fieldKeys.map((key) => {
      const option = approvalFieldOptions.find((item) => item.key === key)
      return {
        key,
        label: option?.label || key
      }
    })
  }
}

function buildApprovalFlowConfig() {
  return {
    approvers: approvalTypeForm.approverId ? [Number(approvalTypeForm.approverId)] : []
  }
}

function resetApprovalFormData() {
  approvalForm.formData = {}
  selectedApprovalFields.value.forEach((field) => {
    approvalForm.formData[field.key] = ''
  })
}

function buildApprovalFormData() {
  return selectedApprovalFields.value.reduce((data, field) => {
    data[field.key] = approvalForm.formData[field.key] || ''
    return data
  }, {})
}

function resetApprovalTypeForm() {
  editingApprovalTypeId.value = null
  approvalTypeForm.typeName = ''
  approvalTypeForm.typeCode = ''
  approvalTypeForm.fieldKeys = ['reason']
  approvalTypeForm.approverId = ''
  approvalTypeForm.status = 'ACTIVE'
}

async function ensureEmployeeOptions() {
  if (employees.value.length) return
  try {
    await loadEmployees()
  } catch {
    employees.value = []
  }
}

async function openCreateApprovalTypeDialog() {
  resetApprovalTypeForm()
  await ensureEmployeeOptions()
  approvalTypeDialogOpen.value = true
}

async function editApprovalType(row) {
  editingApprovalTypeId.value = row.id
  approvalTypeForm.typeName = row.typeName
  approvalTypeForm.typeCode = row.typeCode
  approvalTypeForm.fieldKeys = normalizeApprovalFieldKeys(row.formSchema)
  approvalTypeForm.approverId = normalizeApprovalApproverId(row.flowConfig)
  approvalTypeForm.status = row.status
  await ensureEmployeeOptions()
  approvalTypeDialogOpen.value = true
}

async function saveApprovalType() {
  loading.value = true
  try {
    const payload = {
      typeName: approvalTypeForm.typeName,
      typeCode: approvalTypeForm.typeCode,
      formSchema: buildApprovalFormSchema(),
      flowConfig: buildApprovalFlowConfig(),
      status: approvalTypeForm.status
    }
    if (editingApprovalTypeId.value) {
      await updateApprovalTypeApi(editingApprovalTypeId.value, {
        typeName: payload.typeName,
        formSchema: payload.formSchema,
        flowConfig: payload.flowConfig,
        status: payload.status
      })
      showSuccess('审批类型已更新')
    } else {
      await createApprovalTypeApi(payload)
      showSuccess('审批类型已新增')
    }
    resetApprovalTypeForm()
    approvalTypeDialogOpen.value = false
    await loadApprovalTypes()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeApprovalType(id) {
  if (!(await requestConfirm('删除审批类型', '确认删除该审批类型？'))) return
  loading.value = true
  try {
    await deleteApprovalTypeApi(id)
    await loadApprovalTypes()
    showSuccess('审批类型已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function submitApproval() {
  loading.value = true
  try {
    await submitApprovalApi({
      typeId: Number(approvalForm.typeId),
      title: approvalForm.title,
      formData: buildApprovalFormData()
    })
    approvalForm.title = ''
    approvalForm.formData = {}
    approvalSubmitDialogOpen.value = false
    await Promise.all([loadApprovals(), loadDashboard(), loadTodos()])
    showSuccess('审批已提交')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function openApprovalSubmitDialog() {
  approvalForm.typeId = ''
  approvalForm.title = ''
  approvalForm.formData = {}
  approvalSubmitDialogOpen.value = true
}

async function showApprovalDetail(id) {
  loading.value = true
  try {
    approvalDetail.value = await getApprovalDetailApi(id)
    openDetailDialog('审批详情', approvalDetail.value)
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleApprovalAction(action, row) {
  const result = await requestPrompt('处理审批', [{ name: 'comment', label: '处理意见', value: '', type: 'textarea' }])
  if (!result) return
  loading.value = true
  try {
    if (action === 'approve') await approveApprovalApi(row.id, { comment: result.comment })
    if (action === 'reject') await rejectApprovalApi(row.id, { comment: result.comment })
    if (action === 'withdraw') await withdrawApprovalApi(row.id, { comment: result.comment })
    await loadApprovals()
    showSuccess('审批已处理')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleTransfer(row) {
  await ensureEmployeeOptions()
  const result = await requestPrompt('转交审批', [
    { name: 'targetEmployeeId', label: '转交员工', value: '', type: 'select', options: employees.value.map((employee) => ({ value: employee.id, label: `${employee.realName}（${employee.employeeNo}）` })) },
    { name: 'comment', label: '转交意见', value: '', type: 'textarea' }
  ])
  if (!result?.targetEmployeeId) return
  loading.value = true
  try {
    await transferApprovalApi(row.id, { targetEmployeeId: Number(result.targetEmployeeId), comment: result.comment || '' })
    await loadApprovals()
    showSuccess('审批已转交')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchApprovals() {
  loading.value = true
  try {
    await loadApprovalPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function saveAttendanceRule() {
  loading.value = true
  try {
    await saveAttendanceRuleApi({
      ruleName: attendanceRuleForm.ruleName,
      workDays: attendanceRuleForm.workDays,
      workStartTime: attendanceRuleForm.workStartTime,
      workEndTime: attendanceRuleForm.workEndTime,
      deptScope: attendanceRuleForm.deptScopeIds.map(Number),
      status: attendanceRuleForm.status
    })
    attendanceRuleDialogOpen.value = false
    await loadAttendancePage()
    showSuccess('考勤规则已保存')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function openAttendanceRuleDialog(rule = null) {
  if (rule) {
    attendanceRuleForm.ruleName = rule.ruleName
    attendanceRuleForm.workDays = rule.workDays
    attendanceRuleForm.workStartTime = String(rule.workStartTime || '').slice(0, 5)
    attendanceRuleForm.workEndTime = String(rule.workEndTime || '').slice(0, 5)
    attendanceRuleForm.deptScopeIds = (rule.deptScope || []).map(String)
    attendanceRuleForm.status = rule.status
  } else {
    attendanceRuleForm.deptScopeIds = flatDepartments.value.map((dept) => String(dept.id))
  }
  attendanceRuleDialogOpen.value = true
}

async function handleClock(clockType) {
  loading.value = true
  try {
    await clockApi({ clockType, location: '' })
    await Promise.all([loadDashboard(), loadAttendancePage()])
    showSuccess(clockType === 'ON_DUTY' ? '上班打卡成功' : '下班打卡成功')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchAttendance() {
  loading.value = true
  try {
    await loadAttendancePage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function correctAttendance(row) {
  const result = await requestPrompt('修正考勤', [
    { name: 'status', label: '考勤状态', value: row.status, type: 'text' },
    { name: 'reason', label: '修正原因', value: '', type: 'textarea' }
  ])
  if (!result?.status) return
  loading.value = true
  try {
    await correctAttendanceDailyApi(row.id, { status: result.status, reason: result.reason || '' })
    await loadAttendancePage()
    showSuccess('考勤已修正')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetNoticeForm() {
  editingNoticeId.value = null
  noticeForm.title = ''
  noticeForm.noticeType = '公司通知'
  noticeForm.content = ''
  noticeForm.scopeMode = 'ALL'
  noticeForm.scopeDeptIds = []
  noticeForm.publishAt = ''
  noticeForm.status = 'DRAFT'
}

function syncNoticeScope(scope = []) {
  const deptScopes = scope.filter((item) => item.scopeType === 'DEPT' && item.scopeId)
  if (!scope.length || scope.some((item) => item.scopeType === 'ALL')) {
    noticeForm.scopeMode = 'ALL'
    noticeForm.scopeDeptIds = []
    return
  }
  noticeForm.scopeMode = 'DEPT'
  noticeForm.scopeDeptIds = deptScopes.map((item) => String(item.scopeId))
}

function buildNoticeScope() {
  if (noticeForm.scopeMode === 'ALL') return [{ scopeType: 'ALL', scopeId: null }]
  return noticeForm.scopeDeptIds.map((deptId) => ({ scopeType: 'DEPT', scopeId: Number(deptId) }))
}

function openCreateNoticeDialog() {
  resetNoticeForm()
  noticeDialogOpen.value = true
}

async function editNotice(row) {
  loading.value = true
  try {
    const detail = await getNoticeDetailApi(row.id)
    editingNoticeId.value = row.id
    noticeForm.title = detail.notice.title
    noticeForm.noticeType = detail.notice.noticeType
    noticeForm.content = detail.notice.content
    syncNoticeScope(detail.scope || [])
    noticeForm.publishAt = detail.notice.publishAt ? detail.notice.publishAt.slice(0, 16) : ''
    noticeForm.status = detail.notice.status
    noticeDialogOpen.value = true
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function saveNotice() {
  loading.value = true
  try {
    const payload = {
      title: noticeForm.title,
      noticeType: noticeForm.noticeType,
      content: noticeForm.content,
      scope: buildNoticeScope(),
      publishAt: noticeForm.publishAt ? new Date(noticeForm.publishAt).toISOString() : null,
      status: noticeForm.status
    }
    if (editingNoticeId.value) {
      await updateNoticeApi(editingNoticeId.value, payload)
      showSuccess('公告已更新')
    } else {
      await createNoticeApi(payload)
      showSuccess('公告已新增')
    }
    resetNoticeForm()
    noticeDialogOpen.value = false
    await Promise.all([loadNoticePage(), loadDashboard()])
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeNotice(id) {
  if (!(await requestConfirm('删除公告', '确认删除该公告？'))) return
  loading.value = true
  try {
    await deleteNoticeApi(id)
    await loadNoticePage()
    showSuccess('公告已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function showNoticeDetail(id) {
  loading.value = true
  try {
    noticeDetail.value = await getNoticeDetailApi(id)
    openDetailDialog('公告详情', noticeDetail.value)
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function confirmNoticeRead(id) {
  loading.value = true
  try {
    await readNoticeApi(id)
    showSuccess('已确认阅读')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchNotices() {
  loading.value = true
  try {
    await loadNoticePage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetMeetingRoomForm() {
  editingMeetingRoomId.value = null
  meetingRoomForm.roomName = ''
  meetingRoomForm.roomCode = ''
  meetingRoomForm.location = ''
  meetingRoomForm.capacity = 8
  meetingRoomForm.equipment = ''
  meetingRoomForm.status = 'ACTIVE'
}

function openCreateMeetingRoomDialog() {
  resetMeetingRoomForm()
  meetingRoomDialogOpen.value = true
}

function editMeetingRoom(row) {
  editingMeetingRoomId.value = row.id
  meetingRoomForm.roomName = row.roomName
  meetingRoomForm.roomCode = row.roomCode
  meetingRoomForm.location = row.location || ''
  meetingRoomForm.capacity = row.capacity
  meetingRoomForm.equipment = row.equipment || ''
  meetingRoomForm.status = row.status
  meetingRoomDialogOpen.value = true
}

async function saveMeetingRoom() {
  loading.value = true
  try {
    const payload = {
      roomName: meetingRoomForm.roomName,
      roomCode: meetingRoomForm.roomCode,
      location: meetingRoomForm.location || null,
      capacity: Number(meetingRoomForm.capacity || 0),
      equipment: meetingRoomForm.equipment || null,
      status: meetingRoomForm.status
    }
    if (editingMeetingRoomId.value) {
      await updateMeetingRoomApi(editingMeetingRoomId.value, {
        roomName: payload.roomName,
        location: payload.location,
        capacity: payload.capacity,
        equipment: payload.equipment,
        status: payload.status
      })
      showSuccess('会议室已更新')
    } else {
      await createMeetingRoomApi(payload)
      showSuccess('会议室已新增')
    }
    resetMeetingRoomForm()
    meetingRoomDialogOpen.value = false
    await loadMeetingPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeMeetingRoom(id) {
  if (!(await requestConfirm('删除会议室', '确认删除该会议室？'))) return
  loading.value = true
  try {
    await deleteMeetingRoomApi(id)
    await loadMeetingPage()
    showSuccess('会议室已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function createMeetingBooking() {
  loading.value = true
  try {
    await createMeetingBookingApi({
      roomId: Number(meetingBookingForm.roomId),
      subject: meetingBookingForm.subject,
      startTime: new Date(meetingBookingForm.startTime).toISOString(),
      endTime: new Date(meetingBookingForm.endTime).toISOString(),
      participantIds: meetingBookingForm.participantIds.map(Number)
    })
    meetingBookingForm.subject = ''
    meetingBookingForm.startTime = ''
    meetingBookingForm.endTime = ''
    meetingBookingForm.participantIds = []
    meetingBookingDialogOpen.value = false
    await loadMeetingPage()
    showSuccess('会议室已预订')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function openMeetingBookingDialog() {
  meetingBookingForm.roomId = ''
  meetingBookingForm.subject = ''
  meetingBookingForm.startTime = ''
  meetingBookingForm.endTime = ''
  meetingBookingForm.participantIds = []
  await ensureEmployeeOptions()
  meetingBookingDialogOpen.value = true
}

async function cancelMeetingBooking(row) {
  const result = await requestPrompt('取消预订', [{ name: 'cancelReason', label: '取消原因', value: '', type: 'textarea' }])
  if (!result) return
  loading.value = true
  try {
    await cancelMeetingBookingApi(row.id, { cancelReason: result.cancelReason || '' })
    await loadMeetingPage()
    showSuccess('预订已取消')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchMeetings() {
  loading.value = true
  try {
    await loadMeetingPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function saveFolder() {
  loading.value = true
  try {
    await createFolderApi({
      parentId: Number(folderForm.parentId || 0),
      folderName: folderForm.folderName
    })
    folderForm.parentId = 0
    folderForm.folderName = ''
    folderDialogOpen.value = false
    await loadFilePage()
    showSuccess('文件夹已创建')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function openFolderDialog() {
  folderForm.parentId = 0
  folderForm.folderName = ''
  folderDialogOpen.value = true
}

async function handleUploadFile(event) {
  const file = event.target.files?.[0]
  if (!file) return
  if (!fileFilter.folderId) {
    showError(new Error('请先选择文件夹'))
    event.target.value = ''
    return
  }
  loading.value = true
  try {
    await uploadFileApi(fileFilter.folderId, file)
    await loadFilePage()
    showSuccess('文件已上传')
  } catch (error) {
    showError(error)
  } finally {
    event.target.value = ''
    loading.value = false
  }
}

async function handleDownloadFile(row) {
  loading.value = true
  try {
    const blob = await downloadFileApi(row.id)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = row.fileName
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeFile(id) {
  if (!(await requestConfirm('删除文件', '确认删除该文件？'))) return
  loading.value = true
  try {
    await deleteFileApi(id)
    await loadFilePage()
    showSuccess('文件已删除')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function editFilePermissions(row) {
  filePermissionForm.fileId = row.id
  filePermissionForm.roleIds = []
  filePermissionDialogOpen.value = true
}

async function saveFilePermissions() {
  loading.value = true
  try {
    await saveFilePermissionsApi(filePermissionForm.fileId, {
      permissions: filePermissionForm.roleIds.map((roleId) => ({
        subjectType: 'ROLE',
        subjectId: Number(roleId),
        permissionType: 'READ'
      }))
    })
    filePermissionDialogOpen.value = false
    showSuccess('文件授权已保存')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchFiles() {
  loading.value = true
  try {
    await loadFilePage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function resetAssetForm() {
  editingAssetId.value = null
  assetForm.assetNo = ''
  assetForm.assetName = ''
  assetForm.assetType = '电脑'
  assetForm.status = 'IDLE'
  assetForm.deptId = ''
  assetForm.responsibleEmployeeId = ''
}

async function openCreateAssetDialog() {
  resetAssetForm()
  await Promise.all([loadDepartments(), ensureEmployeeOptions()])
  assetDialogOpen.value = true
}

async function editAsset(row) {
  editingAssetId.value = row.id
  assetForm.assetNo = row.assetNo
  assetForm.assetName = row.assetName
  assetForm.assetType = row.assetType
  assetForm.status = row.status
  assetForm.deptId = row.deptId || ''
  assetForm.responsibleEmployeeId = row.responsibleEmployeeId || ''
  await Promise.all([loadDepartments(), ensureEmployeeOptions()])
  assetDialogOpen.value = true
}

async function saveAsset() {
  loading.value = true
  try {
    const payload = {
      assetNo: assetForm.assetNo,
      assetName: assetForm.assetName,
      assetType: assetForm.assetType,
      status: assetForm.status,
      deptId: assetForm.deptId ? Number(assetForm.deptId) : null,
      responsibleEmployeeId: assetForm.responsibleEmployeeId ? Number(assetForm.responsibleEmployeeId) : null
    }
    if (editingAssetId.value) {
      await updateAssetApi(editingAssetId.value, {
        assetName: payload.assetName,
        assetType: payload.assetType,
        status: payload.status,
        deptId: payload.deptId,
        responsibleEmployeeId: payload.responsibleEmployeeId
      })
      showSuccess('资产已更新')
    } else {
      await createAssetApi(payload)
      showSuccess('资产已新增')
    }
    resetAssetForm()
    assetDialogOpen.value = false
    await loadAssetPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function showAssetDetail(id) {
  loading.value = true
  try {
    assetDetail.value = await getAssetDetailApi(id)
    assetDetailDialogOpen.value = true
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function openAssetActionDialog(action, row) {
  assetActionForm.action = action
  assetActionForm.assetId = row.id
  assetActionForm.assetName = row.assetName
  assetActionForm.employeeId = action === 'assign' ? row.responsibleEmployeeId || '' : ''
  assetActionForm.deptId = action === 'assign' ? row.deptId || '' : ''
  assetActionForm.reason = ''
  await Promise.all([loadDepartments(), ensureEmployeeOptions()])
  assetActionDialogOpen.value = true
}

async function submitAssetAction() {
  if (assetActionForm.action === 'assign' && !assetActionForm.employeeId) {
    showError(new Error('请选择领用员工'))
    return
  }
  loading.value = true
  try {
    const payload = {
      employeeId: assetActionForm.employeeId ? Number(assetActionForm.employeeId) : null,
      deptId: assetActionForm.deptId ? Number(assetActionForm.deptId) : null,
      reason: assetActionForm.reason
    }
    if (assetActionForm.action === 'assign') await assignAssetApi(assetActionForm.assetId, payload)
    if (assetActionForm.action === 'return') await returnAssetApi(assetActionForm.assetId, { reason: assetActionForm.reason })
    if (assetActionForm.action === 'repair') await repairAssetApi(assetActionForm.assetId, { reason: assetActionForm.reason })
    if (assetActionForm.action === 'scrap') await scrapAssetApi(assetActionForm.assetId, { reason: assetActionForm.reason })
    assetActionDialogOpen.value = false
    await loadAssetPage()
    showSuccess('资产操作完成')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function openAssetCheckDialog() {
  assetCheckForm.checkName = ''
  assetCheckForm.deptId = ''
  await loadDepartments()
  assetCheckDialogOpen.value = true
}

async function saveAssetCheck() {
  loading.value = true
  try {
    await createAssetCheckApi({
      checkName: assetCheckForm.checkName,
      deptId: Number(assetCheckForm.deptId)
    })
    assetCheckForm.checkName = ''
    assetCheckForm.deptId = ''
    assetCheckDialogOpen.value = false
    await loadAssetPage()
    showSuccess('盘点已创建')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function createAssetCheckDetailRow(asset = null) {
  // 新增盘点明细默认带入当前资产状态，减少管理员重复选择。
  return {
    assetId: asset?.id ? String(asset.id) : '',
    actualStatus: asset?.status || 'IN_USE',
    result: 'NORMAL'
  }
}

function addAssetCheckDetailRow() {
  assetCheckDetailForm.details.push(createAssetCheckDetailRow())
}

function removeAssetCheckDetailRow(index) {
  assetCheckDetailForm.details.splice(index, 1)
  if (!assetCheckDetailForm.details.length) {
    addAssetCheckDetailRow()
  }
}

function buildAssetCheckDetails() {
  // 表单行只服务于前端交互，提交前转换为后端要求的 details 数组结构。
  return assetCheckDetailForm.details.map((item) => ({
    assetId: Number(item.assetId),
    actualStatus: item.actualStatus,
    result: item.result
  }))
}

function openAssetCheckDetailDialog(check) {
  assetCheckDetailForm.checkId = check?.id || ''
  assetCheckDetailForm.checkNo = check?.checkNo || ''
  assetCheckDetailForm.checkName = check?.checkName || ''
  assetCheckDetailForm.deptId = check?.deptId || ''
  assetCheckDetailForm.details = [
    createAssetCheckDetailRow(assets.value.find((asset) => String(asset.deptId) === String(check?.deptId)) || assets.value[0])
  ]
  assetCheckDetailDialogOpen.value = true
}

async function saveAssetCheckDetails() {
  const details = buildAssetCheckDetails()
  if (!assetCheckDetailForm.checkId) {
    showError(new Error('请选择盘点单'))
    return
  }
  if (!details.length || details.some((item) => !item.assetId || !item.actualStatus || !item.result)) {
    showError(new Error('请完整填写盘点明细'))
    return
  }
  loading.value = true
  try {
    await submitAssetCheckDetailsApi(assetCheckDetailForm.checkId, {
      details
    })
    assetCheckDetailDialogOpen.value = false
    await loadAssetPage()
    showSuccess('盘点明细已提交')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchAssets() {
  loading.value = true
  try {
    await loadAssetPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchReports() {
  loading.value = true
  try {
    await loadReportPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function loadDictItems(typeId = systemFilter.selectedDictTypeId) {
  if (!typeId) {
    dictItems.value = []
    return
  }
  const data = await getDictItemsApi(typeId)
  dictItems.value = data.itemList || []
}

async function handleDictTypeChange() {
  loading.value = true
  try {
    await loadDictItems()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function saveDictItem() {
  if (!systemFilter.selectedDictTypeId) {
    showError(new Error('请选择字典类型'))
    return
  }
  loading.value = true
  try {
    await saveDictItemApi(systemFilter.selectedDictTypeId, {
      itemLabel: dictItemForm.itemLabel,
      itemValue: dictItemForm.itemValue,
      sortOrder: Number(dictItemForm.sortOrder || 0),
      status: dictItemForm.status
    })
    dictItemForm.itemLabel = ''
    dictItemForm.itemValue = ''
    dictItemForm.sortOrder = 0
    dictItemDialogOpen.value = false
    await loadDictItems()
    showSuccess('字典项已保存')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function openDictItemDialog(typeId = systemFilter.selectedDictTypeId) {
  systemFilter.selectedDictTypeId = typeId || ''
  dictItemForm.itemLabel = ''
  dictItemForm.itemValue = ''
  dictItemForm.sortOrder = 0
  dictItemForm.status = 'ACTIVE'
  dictItemDialogOpen.value = true
}

function editConfig(row) {
  configForm.id = row.id
  configForm.configValue = row.configValue || ''
  configDialogOpen.value = true
}

async function saveConfig() {
  if (!configForm.id) {
    showError(new Error('请选择配置'))
    return
  }
  loading.value = true
  try {
    await updateConfigApi(configForm.id, { configValue: configForm.configValue })
    configDialogOpen.value = false
    await loadSystemPage()
    showSuccess('配置已更新')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function searchSystem() {
  loading.value = true
  try {
    await loadSystemPage()
    await loadDictItems()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (!authToken.value) {
    return
  }
  loading.value = true
  try {
    await refreshAll()
  } catch {
    clearToken()
    authToken.value = ''
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="app-shell">
    <section v-if="!isLoggedIn" class="login-page">
      <div class="login-shell">
        <div class="login-panel">
          <div class="login-brand">
            <span class="brand-mark">OA</span>
            <div>
              <p>Office Management</p>
              <h1>办公管理系统</h1>
            </div>
          </div>
          <div class="login-copy">
            <h2>欢迎回来</h2>
            <p>统一处理审批、考勤、会议、文件与资产，让日常办公更清晰可控。</p>
          </div>
          <form class="form login-form" @submit.prevent="handleLogin">
            <label>
              <span>账号</span>
              <input v-model="loginForm.username" autocomplete="username" placeholder="请输入账号" />
            </label>
            <label>
              <span>密码</span>
              <input
                v-model="loginForm.password"
                type="password"
                autocomplete="current-password"
                placeholder="请输入密码"
              />
            </label>
            <button class="primary login-submit" :disabled="loading">
              {{ loading ? '正在进入系统' : '登录并进入工作台' }}
            </button>
          </form>
          <p v-if="errorMessage" class="message error">{{ errorMessage }}</p>
        </div>

        <aside class="login-visual" aria-label="办公管理系统概览">
          <div class="visual-stage">
            <div class="visual-orbit visual-orbit-one"></div>
            <div class="visual-orbit visual-orbit-two"></div>
            <div class="visual-command">
              <div class="visual-topline">
                <span>今日办公中枢</span>
                <strong>09:30</strong>
              </div>
              <div class="visual-hero">
                <div>
                  <p>审批流转</p>
                  <h2>18 个事项正在推进</h2>
                </div>
                <div class="flow-line">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
              <div class="visual-grid">
                <article>
                  <span>待办审批</span>
                  <strong>12</strong>
                  <small>请假 · 报销 · 用章</small>
                </article>
                <article>
                  <span>会议预订</span>
                  <strong>06</strong>
                  <small>本周会议室安排</small>
                </article>
                <article>
                  <span>资产领用</span>
                  <strong>24</strong>
                  <small>设备与耗材台账</small>
                </article>
                <article>
                  <span>考勤异常</span>
                  <strong>03</strong>
                  <small>补卡与外勤待确认</small>
                </article>
              </div>
              <div class="visual-card">
                <div>
                  <span class="status-dot"></span>
                  <span>系统服务正常</span>
                </div>
                <strong>99.9%</strong>
              </div>
            </div>
            <div class="visual-side-card side-card-top">
              <span>本周会议</span>
              <strong>32</strong>
            </div>
            <div class="visual-side-card side-card-bottom">
              <span>文件归档</span>
              <strong>86%</strong>
            </div>
          </div>
        </aside>
      </div>
    </section>

    <section v-else class="dashboard-page">
      <aside class="sidebar">
        <div>
          <h1>办公管理系统</h1>
          <p>{{ user.realName }} · {{ user.username }}</p>
        </div>
        <nav>
          <button
            v-for="menu in visibleMenus"
            :key="menu.view"
            :class="{ active: activeView === menu.view }"
            @click="switchView(menu.view)"
          >
            {{ menu.title }}
          </button>
        </nav>
      </aside>

      <section class="content">
        <header class="topbar">
          <div>
            <h2>{{ pageTitle }}</h2>
            <p>当前角色：{{ roles.map((role) => role.roleName).join('、') || '暂无角色' }}</p>
          </div>
          <div class="topbar-actions">
            <button class="ghost" @click="openProfileDialog">个人信息</button>
            <button class="ghost" @click="handleLogout">退出</button>
          </div>
        </header>

        <p v-if="errorMessage" class="message error">{{ errorMessage }}</p>
        <p v-if="successMessage" class="message success">{{ successMessage }}</p>

        <template v-if="activeView === 'dashboard'">
          <section class="stats">
          <article>
            <span>待办事项</span>
            <strong>{{ overview?.todoCount ?? 0 }}</strong>
          </article>
          <article>
            <span>审批中</span>
            <strong>{{ overview?.approvalCount ?? 0 }}</strong>
          </article>
          <article>
            <span>今日考勤</span>
            <strong>{{ overview?.attendanceToday?.status || '暂无' }}</strong>
          </article>
          </section>

          <section class="grid">
          <article class="panel">
            <div class="panel-head">
              <h3>我的待办</h3>
              <select v-model="todoStatus" @change="handleStatusChange">
                <option value="">全部</option>
                <option value="PENDING">待处理</option>
                <option value="DONE">已完成</option>
                <option value="CANCELLED">已取消</option>
              </select>
            </div>
            <div v-if="todos.length === 0" class="empty">暂无待办</div>
            <ul v-else class="todo-list">
              <li v-for="todo in todos" :key="todo.id">
                <div>
                  <strong>{{ todo.title }}</strong>
                  <span>{{ todo.bizType }} · {{ todo.priority }} · {{ todo.status }}</span>
                </div>
                <button v-if="todo.status === 'PENDING'" @click="handleDoneTodo(todo.id)">完成</button>
              </li>
            </ul>
            <p class="muted">共 {{ total }} 条</p>
          </article>

          <article class="panel">
            <h3>公告通知</h3>
            <div v-if="!overview?.noticeList?.length" class="empty">暂无公告</div>
            <ul v-else class="notice-list">
              <li v-for="notice in overview.noticeList" :key="notice.id">
                <strong>{{ notice.title }}</strong>
                <span>{{ notice.noticeType }} · {{ formatShortDateTime(notice.publishAt) }}</span>
              </li>
            </ul>
          </article>
          </section>
        </template>

        <template v-else-if="activeView === 'organization'">
          <section class="grid">
            <article v-if="canManageOrganization" class="panel wide">
              <div class="panel-head">
                <h3>部门树</h3>
                <button class="primary" @click="openCreateDepartmentDialog">新增部门</button>
              </div>
              <div v-if="flatDepartments.length === 0" class="empty">暂无部门</div>
              <table v-else class="data-table">
                <thead>
                  <tr>
                    <th>部门名称</th>
                    <th>编码</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="dept in flatDepartments" :key="dept.id">
                    <td>{{ '　'.repeat(dept.level) }}{{ dept.deptName }}</td>
                    <td>{{ dept.deptCode }}</td>
                    <td>{{ dept.status }}</td>
                    <td class="actions">
                      <button class="text" @click="editDepartment(dept)">编辑</button>
                      <button class="text danger" @click="removeDepartment(dept.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article v-if="canManageOrganization" class="panel wide">
              <div class="panel-head">
                <h3>岗位列表</h3>
                <div class="toolbar">
                  <select v-model="selectedDeptId" @change="handleDeptFilterChange">
                    <option value="">全部部门</option>
                    <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                      {{ '　'.repeat(dept.level) }}{{ dept.deptName }}
                    </option>
                  </select>
                  <button class="primary" @click="openCreatePositionDialog">新增岗位</button>
                </div>
              </div>
              <div v-if="positions.length === 0" class="empty">暂无岗位</div>
              <table v-else class="data-table">
                <thead>
                  <tr>
                    <th>岗位名称</th>
                    <th>编码</th>
                    <th>部门ID</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="position in positions" :key="position.id">
                    <td>{{ position.positionName }}</td>
                    <td>{{ position.positionCode }}</td>
                    <td>{{ position.deptId }}</td>
                    <td>{{ position.status }}</td>
                    <td class="actions">
                      <button class="text" @click="editPosition(position)">编辑</button>
                      <button class="text danger" @click="removePosition(position.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ positionTotal }} 条</p>
            </article>
          </section>
        </template>

        <template v-else-if="activeView === 'employees'">
          <section class="grid">
            <article v-if="canManageApprovals" class="panel wide">
              <div class="panel-head">
                <h3>员工列表</h3>
                <div class="toolbar">
                  <input v-model="employeeFilter.keyword" placeholder="姓名/工号/手机号" />
                  <select v-model="employeeFilter.deptId">
                    <option value="">全部部门</option>
                    <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                      {{ dept.deptName }}
                    </option>
                  </select>
                  <select v-model="employeeFilter.status">
                    <option value="">全部状态</option>
                    <option value="ACTIVE">在职</option>
                    <option value="RESIGNED">离职</option>
                    <option value="DISABLED">停用</option>
                  </select>
                  <button class="primary" @click="openCreateEmployeeDialog">新增员工</button>
                  <button class="ghost" @click="searchEmployees">查询</button>
                  <button class="ghost" @click="handleExportEmployees">导出</button>
                  <label class="upload-button">
                    导入
                    <input type="file" accept=".csv" @change="handleImportEmployees" />
                  </label>
                </div>
              </div>
              <div v-if="employees.length === 0" class="empty">暂无员工</div>
              <table v-else class="data-table">
                <thead>
                  <tr>
                    <th>工号</th>
                    <th>姓名</th>
                    <th>手机号</th>
                    <th>部门ID</th>
                    <th>岗位ID</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="employee in employees" :key="employee.id">
                    <td>{{ employee.employeeNo }}</td>
                    <td>{{ employee.realName }}</td>
                    <td>{{ employee.mobile }}</td>
                    <td>{{ employee.deptId }}</td>
                    <td>{{ employee.positionId }}</td>
                    <td>{{ employee.employeeStatus }}</td>
                    <td class="actions">
                      <button class="text" @click="editEmployee(employee)">编辑</button>
                      <button
                        v-if="employee.employeeStatus !== 'RESIGNED'"
                        class="text danger"
                        @click="resignEmployee(employee)"
                      >
                        离职
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ employeeTotal }} 条</p>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'permissions'">
          <section class="grid">
            <article class="panel wide">
              <div class="panel-head">
                <h3>用户列表</h3>
                <div class="toolbar">
                  <input v-model="userFilter.keyword" placeholder="账号/员工ID" />
                  <select v-model="userFilter.status">
                    <option value="">全部状态</option>
                    <option value="ACTIVE">启用</option>
                    <option value="LOCKED">锁定</option>
                    <option value="DISABLED">停用</option>
                  </select>
                  <button class="primary" @click="openCreateUserDialog">新增用户</button>
                  <button class="ghost" @click="searchPermissions">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>员工ID</th><th>账号</th><th>角色</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in sysUsers" :key="row.id">
                    <td>{{ row.id }}</td><td>{{ row.employeeId }}</td><td>{{ row.username }}</td><td>{{ roleNames(row.roleIds) }}</td><td>{{ row.status }}</td>
                    <td class="actions">
                      <button class="text" @click="editUser(row)">编辑</button>
                      <button class="text" @click="resetPassword(row)">重置密码</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ sysUserTotal }} 条</p>
            </article>

            <article class="panel">
              <div class="panel-head">
                <h3>角色列表</h3>
                <button class="primary" @click="openCreateRoleDialog">新增角色</button>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>编码</th><th>权限</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in sysRoles" :key="row.id">
                    <td>{{ row.id }}</td><td>{{ row.roleName }}</td><td>{{ row.roleCode }}</td><td>{{ row.dataScope }}</td><td>{{ row.status }}</td>
                    <td class="actions">
                      <button class="text" @click="editRole(row)">编辑</button>
                      <button class="text danger" @click="removeRole(row.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ sysRoleTotal }} 条</p>
            </article>

            <article class="panel">
              <div class="panel-head">
                <div>
                  <h3>权限菜单</h3>
                  <p class="panel-desc">这里是系统可授权的菜单和功能权限，编辑角色时可直接勾选分配。</p>
                </div>
              </div>
              <div class="permission-overview">
                <article>
                  <span>菜单分类</span>
                  <strong>{{ menuSummary.roots }}</strong>
                </article>
                <article>
                  <span>权限节点</span>
                  <strong>{{ menuSummary.total }}</strong>
                </article>
              </div>
              <ul class="permission-preview">
                <li v-for="menu in menuTree.slice(0, 6)" :key="menu.id">
                  <strong>{{ menu.menuName }}</strong>
                  <span>{{ menu.menuCode }}</span>
                </li>
              </ul>
              <p class="muted">完整权限请在“角色列表”中点击编辑后分配。</p>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'approvals'">
          <section class="grid">
            <article class="panel wide">
              <div class="panel-head">
                <h3>审批类型列表</h3>
                <div class="toolbar">
                  <input v-model="approvalTypeFilter.keyword" placeholder="类型名称" />
                  <select v-model="approvalTypeFilter.status">
                    <option value="">全部状态</option>
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                  <button class="primary" @click="openCreateApprovalTypeDialog">新增类型</button>
                  <button class="ghost" @click="searchApprovals">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>编码</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="type in approvalTypes" :key="type.id">
                    <td>{{ type.id }}</td>
                    <td>{{ type.typeName }}</td>
                    <td>{{ type.typeCode }}</td>
                    <td>{{ type.status }}</td>
                    <td class="actions">
                      <button class="text" @click="editApprovalType(type)">编辑</button>
                      <button class="text danger" @click="removeApprovalType(type.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ approvalTypeTotal }} 条</p>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>审批列表</h3>
                <div class="toolbar">
                  <select v-model="approvalFilter.typeId">
                    <option value="">全部类型</option>
                    <option v-for="type in approvalTypes" :key="type.id" :value="type.id">{{ type.typeName }}</option>
                  </select>
                  <select v-model="approvalFilter.status">
                    <option value="">全部状态</option>
                    <option value="PROCESSING">审批中</option>
                    <option value="APPROVED">已通过</option>
                    <option value="REJECTED">已驳回</option>
                    <option value="WITHDRAWN">已撤回</option>
                  </select>
                  <input v-if="canManageApprovals" v-model="approvalFilter.applicantId" placeholder="申请人ID" />
                  <button class="primary" @click="openApprovalSubmitDialog">提交审批</button>
                  <button class="ghost" @click="searchApprovals">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>单号</th><th>标题</th><th>类型ID</th><th>申请人</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in approvals" :key="row.id">
                    <td>{{ row.instanceNo }}</td>
                    <td>{{ row.title }}</td>
                    <td>{{ row.typeId }}</td>
                    <td>{{ row.applicantId }}</td>
                    <td>{{ row.status }}</td>
                    <td class="actions">
                      <button class="text" @click="showApprovalDetail(row.id)">详情</button>
                      <button v-if="canManageApprovals && row.status === 'PROCESSING'" class="text" @click="handleApprovalAction('approve', row)">同意</button>
                      <button v-if="canManageApprovals && row.status === 'PROCESSING'" class="text danger" @click="handleApprovalAction('reject', row)">驳回</button>
                      <button v-if="row.status === 'PROCESSING'" class="text" @click="handleApprovalAction('withdraw', row)">撤回</button>
                      <button v-if="canManageApprovals && row.status === 'PROCESSING'" class="text" @click="handleTransfer(row)">转交</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ approvalTotal }} 条</p>
            </article>

          </section>
        </template>
        <template v-else-if="activeView === 'attendance'">
          <section class="grid">
            <article class="panel">
              <h3>考勤打卡</h3>
              <div class="button-row">
                <button class="primary" :disabled="loading" @click="handleClock('ON_DUTY')">上班打卡</button>
                <button class="ghost" :disabled="loading" @click="handleClock('OFF_DUTY')">下班打卡</button>
              </div>
              <p class="muted">当前月份：{{ myAttendanceMonth }}</p>
            </article>

            <article v-if="canManageAttendance" class="panel wide">
              <div class="panel-head">
                <h3>考勤规则</h3>
                <div class="toolbar">
                  <span class="muted">共 {{ attendanceRuleTotal }} 条</span>
                  <button class="primary" @click="openAttendanceRuleDialog()">维护规则</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>工作日</th><th>上班</th><th>下班</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="rule in attendanceRules" :key="rule.id">
                    <td>{{ rule.id }}</td>
                    <td>{{ rule.ruleName }}</td>
                    <td>{{ rule.workDays }}</td>
                    <td><span class="time-chip">{{ formatClock(rule.workStartTime) }}</span></td>
                    <td><span class="time-chip">{{ formatClock(rule.workEndTime) }}</span></td>
                    <td>{{ rule.status }}</td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article v-if="canManageAttendance" class="panel wide">
              <div class="panel-head">
                <h3>我的考勤</h3>
                <div class="toolbar">
                  <input v-model="myAttendanceMonth" class="date-input month-input" type="month" aria-label="考勤月份" />
                  <button class="ghost" @click="searchAttendance">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>日期</th><th>上班</th><th>下班</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="row in myAttendance" :key="row.id">
                    <td><span class="date-text">{{ formatDate(row.attendanceDate) }}</span></td>
                    <td><span class="time-chip">{{ formatClock(row.onDutyTime) }}</span></td>
                    <td><span class="time-chip">{{ formatClock(row.offDutyTime) }}</span></td>
                    <td>{{ row.status }}</td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>考勤统计</h3>
                <div class="toolbar">
                  <select v-model="attendanceFilter.deptId">
                    <option value="">全部部门</option>
                    <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
                  </select>
                  <select v-model="attendanceFilter.employeeId">
                    <option value="">全部员工</option>
                    <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                      {{ employee.realName }}（{{ employee.employeeNo }}）
                    </option>
                  </select>
                  <input v-model="attendanceFilter.startDate" class="date-input" type="date" aria-label="考勤开始日期" />
                  <input v-model="attendanceFilter.endDate" class="date-input" type="date" aria-label="考勤结束日期" />
                  <button class="ghost" @click="searchAttendance">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>员工</th><th>部门</th><th>日期</th><th>上班</th><th>下班</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in attendanceDaily" :key="row.id">
                    <td>{{ employeeName(row.employeeId) }}</td>
                    <td>{{ departmentName(row.deptId) }}</td>
                    <td><span class="date-text">{{ formatDate(row.attendanceDate) }}</span></td>
                    <td><span class="time-chip">{{ formatClock(row.onDutyTime) }}</span></td>
                    <td><span class="time-chip">{{ formatClock(row.offDutyTime) }}</span></td>
                    <td>{{ row.status }}</td>
                    <td><button class="text" @click="correctAttendance(row)">修正</button></td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ attendanceDailyTotal }} 条</p>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'notices'">
          <section class="grid">
            <article class="panel wide">
              <div class="panel-head">
                <h3>公告列表</h3>
                <div class="toolbar">
                  <input v-model="noticeFilter.keyword" placeholder="标题" />
                  <input v-model="noticeFilter.noticeType" placeholder="类型" />
                  <select v-model="noticeFilter.status">
                    <option value="">全部状态</option>
                    <option value="DRAFT">草稿</option>
                    <option value="SCHEDULED">定时</option>
                    <option value="PUBLISHED">已发布</option>
                    <option value="OFFLINE">下线</option>
                  </select>
                  <button v-if="canManageNotices" class="primary" @click="openCreateNoticeDialog">新增公告</button>
                  <button class="ghost" @click="searchNotices">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>标题</th><th>类型</th><th>状态</th><th>发布时间</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in notices" :key="row.id">
                    <td>{{ row.id }}</td>
                    <td>{{ row.title }}</td>
                    <td>{{ row.noticeType }}</td>
                    <td>{{ row.status }}</td>
                    <td><span class="datetime-text">{{ formatDateTime(row.publishAt) }}</span></td>
                    <td class="actions">
                      <button class="text" @click="showNoticeDetail(row.id)">详情</button>
                      <button v-if="canManageNotices" class="text" @click="editNotice(row)">编辑</button>
                      <button class="text" @click="confirmNoticeRead(row.id)">已读</button>
                      <button v-if="canManageNotices" class="text danger" @click="removeNotice(row.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ noticeTotal }} 条</p>
            </article>

          </section>
        </template>
        <template v-else-if="activeView === 'meetings'">
          <section class="grid">
            <article class="panel wide">
              <div class="panel-head">
                <h3>会议室列表</h3>
                <div class="toolbar">
                  <input v-model="meetingRoomFilter.keyword" placeholder="名称/编码" />
                  <select v-model="meetingRoomFilter.status">
                    <option value="">全部状态</option>
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                  <button v-if="canManageMeetings" class="primary" @click="openCreateMeetingRoomDialog">新增会议室</button>
                  <button class="ghost" @click="searchMeetings">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>编码</th><th>位置</th><th>容量</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="room in meetingRooms" :key="room.id">
                    <td>{{ room.id }}</td>
                    <td>{{ room.roomName }}</td>
                    <td>{{ room.roomCode }}</td>
                    <td>{{ room.location || '-' }}</td>
                    <td>{{ room.capacity }}</td>
                    <td>{{ room.status }}</td>
                    <td class="actions">
                      <button v-if="canManageMeetings" class="text" @click="editMeetingRoom(room)">编辑</button>
                      <button v-if="canManageMeetings" class="text danger" @click="removeMeetingRoom(room.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ meetingRoomTotal }} 条</p>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>预订日历</h3>
                <div class="toolbar">
                  <select v-model="meetingCalendarFilter.roomId">
                    <option value="">全部会议室</option>
                    <option v-for="room in meetingRooms" :key="room.id" :value="room.id">{{ room.roomName }}</option>
                  </select>
                  <input v-model="meetingCalendarFilter.startDate" class="date-input" type="date" aria-label="预订开始日期" />
                  <input v-model="meetingCalendarFilter.endDate" class="date-input" type="date" aria-label="预订结束日期" />
                  <button class="primary" @click="openMeetingBookingDialog">预订会议室</button>
                  <button class="ghost" @click="searchMeetings">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>会议室ID</th><th>主题</th><th>开始</th><th>结束</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="booking in meetingBookings" :key="booking.id">
                    <td>{{ booking.id }}</td>
                    <td>{{ booking.roomId }}</td>
                    <td>{{ booking.subject }}</td>
                    <td><span class="datetime-text">{{ formatDateTime(booking.startTime) }}</span></td>
                    <td><span class="datetime-text">{{ formatDateTime(booking.endTime) }}</span></td>
                    <td>{{ booking.status }}</td>
                    <td>
                      <button v-if="booking.status === 'BOOKED'" class="text danger" @click="cancelMeetingBooking(booking)">取消</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'files'">
          <section class="grid">
            <article class="panel">
              <div class="panel-head">
                <h3>文件夹树</h3>
                <button class="primary" @click="openFolderDialog">新建文件夹</button>
              </div>
              <div v-if="flatFolders.length === 0" class="empty">暂无文件夹</div>
              <ul v-else class="menu-tree">
                <li v-for="folder in flatFolders" :key="folder.id">
                  <strong>{{ folder.id }} · {{ '　'.repeat(folder.level) }}{{ folder.folderName }}</strong>
                  <span>{{ folder.status }}</span>
                </li>
              </ul>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>文件列表</h3>
                <div class="toolbar">
                  <select v-model="fileFilter.folderId">
                    <option value="">全部文件夹</option>
                    <option v-for="folder in flatFolders" :key="folder.id" :value="folder.id">
                      {{ '　'.repeat(folder.level) }}{{ folder.folderName }}
                    </option>
                  </select>
                  <input v-model="fileFilter.keyword" placeholder="文件名" />
                  <button v-if="canManageFiles" class="primary" @click="filePermissionDialogOpen = true">文件授权</button>
                  <button class="ghost" @click="searchFiles">查询</button>
                  <label class="upload-button">
                    上传
                    <input type="file" @change="handleUploadFile" />
                  </label>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>文件名</th><th>文件夹ID</th><th>大小</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="file in files" :key="file.id">
                    <td>{{ file.id }}</td>
                    <td>{{ file.fileName }}</td>
                    <td>{{ file.folderId }}</td>
                    <td>{{ file.fileSize }}</td>
                    <td>{{ file.status }}</td>
                    <td class="actions">
                      <button class="text" @click="handleDownloadFile(file)">下载</button>
                      <button v-if="canManageFiles" class="text" @click="editFilePermissions(file)">授权</button>
                      <button v-if="canManageFiles" class="text danger" @click="removeFile(file.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ fileTotal }} 条</p>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'assets'">
          <section class="grid">
            <article v-if="canManageAssets" class="panel wide">
              <div class="panel-head">
                <h3>我的资产</h3>
                <div class="toolbar">
                  <select v-model="myAssetFilter.status">
                    <option value="">全部状态</option>
                    <option value="IN_USE">使用中</option>
                    <option value="REPAIRING">维修中</option>
                  </select>
                  <button class="ghost" @click="searchAssets">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>编号</th><th>名称</th><th>类型</th><th>部门</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="asset in myAssets" :key="asset.id">
                    <td>{{ asset.id }}</td>
                    <td>{{ asset.assetNo }}</td>
                    <td>{{ asset.assetName }}</td>
                    <td>{{ asset.assetType }}</td>
                    <td>{{ asset.deptId || '-' }}</td>
                    <td>{{ displayValue(asset.status) }}</td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ myAssetTotal }} 条</p>
            </article>

            <article v-if="canManageAssets" class="panel wide">
              <div class="panel-head">
                <h3>资产列表</h3>
                <div class="toolbar">
                  <input v-model="assetFilter.keyword" placeholder="编号/名称" />
                  <input v-model="assetFilter.assetType" placeholder="类型" />
                  <select v-model="assetFilter.deptId">
                    <option value="">全部部门</option>
                    <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
                  </select>
                  <select v-model="assetFilter.status">
                    <option value="">全部状态</option>
                    <option value="IDLE">闲置</option>
                    <option value="IN_USE">使用中</option>
                    <option value="REPAIRING">维修中</option>
                    <option value="SCRAPPED">已报废</option>
                  </select>
                  <button class="primary" @click="openCreateAssetDialog">新增资产</button>
                  <button class="ghost" @click="searchAssets">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>编号</th><th>名称</th><th>类型</th><th>部门</th><th>责任人</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="asset in assets" :key="asset.id">
                    <td>{{ asset.id }}</td>
                    <td>{{ asset.assetNo }}</td>
                    <td>{{ asset.assetName }}</td>
                    <td>{{ asset.assetType }}</td>
                    <td>{{ asset.deptId || '-' }}</td>
                    <td>{{ asset.responsibleEmployeeId || '-' }}</td>
                    <td>{{ displayValue(asset.status) }}</td>
                    <td class="actions">
                      <button class="text" @click="showAssetDetail(asset.id)">详情</button>
                      <button class="text" @click="editAsset(asset)">编辑</button>
                      <button class="text" @click="openAssetActionDialog('assign', asset)">领用</button>
                      <button class="text" @click="openAssetActionDialog('return', asset)">归还</button>
                      <button class="text" @click="openAssetActionDialog('repair', asset)">维修</button>
                      <button class="text danger" @click="openAssetActionDialog('scrap', asset)">报废</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ assetTotal }} 条</p>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>盘点列表</h3>
                <div class="toolbar">
                  <select v-model="assetCheckFilter.deptId">
                    <option value="">全部部门</option>
                    <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
                  </select>
                  <select v-model="assetCheckFilter.status">
                    <option value="">全部状态</option>
                    <option value="PROCESSING">盘点中</option>
                    <option value="COMPLETED">已完成</option>
                  </select>
                  <button class="primary" @click="openAssetCheckDialog">新增盘点</button>
                  <button class="ghost" @click="searchAssets">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>编号</th><th>名称</th><th>部门</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="check in assetChecks" :key="check.id">
                    <td>{{ check.id }}</td>
                    <td>{{ check.checkNo }}</td>
                    <td>{{ check.checkName }}</td>
                    <td>{{ check.deptId }}</td>
                    <td>{{ displayValue(check.status) }}</td>
                    <td class="actions">
                      <button class="text" @click="openAssetCheckDetailDialog(check)">提交明细</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ assetCheckTotal }} 条</p>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'reports'">
          <section v-if="canViewReports" class="panel">
            <div class="panel-head">
              <h3>统计筛选</h3>
              <button class="ghost" @click="searchReports">刷新</button>
            </div>
            <div class="toolbar report-filter">
              <select v-model="reportFilter.deptId">
                <option value="">全部部门</option>
                <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
              </select>
              <input v-model="reportFilter.month" class="date-input month-input" type="month" aria-label="报表月份" />
              <input v-model="reportFilter.startDate" class="date-input" type="date" aria-label="报表开始日期" />
              <input v-model="reportFilter.endDate" class="date-input" type="date" aria-label="报表结束日期" />
              <select v-model="reportFilter.typeId">
                <option value="">全部审批类型</option>
                <option v-for="type in approvalTypes" :key="type.id" :value="type.id">{{ type.typeName }}</option>
              </select>
              <input v-model="reportFilter.assetType" placeholder="资产类型" />
            </div>
          </section>

          <section v-if="canViewReports" class="stats">
            <article>
              <span>员工总数</span>
              <strong>{{ employeeStats?.total ?? 0 }}</strong>
            </article>
            <article>
              <span>考勤记录</span>
              <strong>{{ attendanceStats?.total ?? 0 }}</strong>
            </article>
            <article>
              <span>审批数量</span>
              <strong>{{ approvalStats?.total ?? 0 }}</strong>
            </article>
            <article>
              <span>资产数量</span>
              <strong>{{ assetStats?.total ?? 0 }}</strong>
            </article>
          </section>

          <section v-if="canViewReports" class="grid">
            <article class="panel">
              <h3>员工统计</h3>
              <div class="report-summary">
                <div>
                  <span>在职员工</span>
                  <strong>{{ employeeStats?.active ?? 0 }}</strong>
                </div>
                <div>
                  <span>离职员工</span>
                  <strong>{{ employeeStats?.resigned ?? 0 }}</strong>
                </div>
                <div>
                  <span>停用员工</span>
                  <strong>{{ employeeStats?.disabled ?? 0 }}</strong>
                </div>
              </div>
              <div class="breakdown-list">
                <div v-for="row in employeeDeptRows" :key="row.deptId || row.deptName" class="breakdown-row">
                  <span>{{ row.deptName || `部门 ${row.deptId}` }}</span>
                  <strong>{{ row.count }} 人</strong>
                </div>
                <p v-if="!employeeDeptRows.length" class="muted">暂无部门分布数据</p>
              </div>
            </article>
            <article class="panel">
              <h3>考勤统计</h3>
              <div class="breakdown-list">
                <div v-for="row in attendanceStatusRows" :key="row.status" class="breakdown-row">
                  <span>{{ displayValue(row.status) }}</span>
                  <strong>{{ row.count }} 条</strong>
                </div>
                <p v-if="!attendanceStatusRows.length" class="muted">暂无考勤分布数据</p>
              </div>
            </article>
            <article class="panel">
              <h3>审批统计</h3>
              <div class="breakdown-list">
                <div v-for="row in approvalStatusRows" :key="row.status" class="breakdown-row">
                  <span>{{ displayValue(row.status) }}</span>
                  <strong>{{ row.count }} 单</strong>
                </div>
                <p v-if="!approvalStatusRows.length" class="muted">暂无审批分布数据</p>
              </div>
            </article>
            <article class="panel">
              <h3>资产统计</h3>
              <div class="breakdown-list">
                <div v-for="row in assetStatusRows" :key="row.status" class="breakdown-row">
                  <span>{{ displayValue(row.status) }}</span>
                  <strong>{{ row.count }} 件</strong>
                </div>
                <p v-if="!assetStatusRows.length" class="muted">暂无资产分布数据</p>
              </div>
            </article>
          </section>
        </template>
        <template v-else>
          <section v-if="canManageSystem" class="grid">
            <article class="panel">
              <div class="panel-head">
                <div>
                  <h3>基础字典</h3>
                  <p class="panel-desc">维护系统通用状态、审批状态、资产状态等基础选项分类。</p>
                </div>
                <div class="toolbar">
                  <input v-model="systemFilter.dictKeyword" placeholder="分类名称" />
                  <select v-model="systemFilter.dictStatus">
                    <option value="">全部状态</option>
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                  <button class="ghost" @click="searchSystem">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>编码</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="type in dictTypes" :key="type.id">
                    <td>{{ type.id }}</td>
                    <td>{{ type.dictName }}</td>
                    <td>{{ type.dictCode }}</td>
                    <td>{{ type.status }}</td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ dictTypeTotal }} 条</p>
            </article>

            <article class="panel">
              <div class="panel-head">
                <div>
                  <h3>选项维护</h3>
                  <p class="panel-desc">维护当前分类下的下拉框选项和状态枚举值。</p>
                </div>
                <div class="toolbar">
                  <select v-model="systemFilter.selectedDictTypeId" @change="handleDictTypeChange">
                    <option value="">请选择分类</option>
                    <option v-for="type in dictTypes" :key="type.id" :value="type.id">{{ type.dictName }}</option>
                  </select>
                  <button class="primary" @click="openDictItemDialog()">新增选项</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>标签</th><th>值</th><th>排序</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="item in dictItems" :key="item.id">
                    <td>{{ item.id }}</td>
                    <td>{{ item.itemLabel }}</td>
                    <td>{{ item.itemValue }}</td>
                    <td>{{ item.sortOrder }}</td>
                    <td>{{ item.status }}</td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>系统配置</h3>
                <div class="toolbar">
                  <input v-model="systemFilter.configKeyword" placeholder="配置名称" />
                  <button class="ghost" @click="searchSystem">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>键</th><th>值</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="config in configs" :key="config.id">
                    <td>{{ config.id }}</td>
                    <td>{{ config.configName }}</td>
                    <td>{{ config.configKey }}</td>
                    <td>{{ config.configValue }}</td>
                    <td><button class="text" @click="editConfig(config)">编辑</button></td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>操作日志</h3>
                <div class="toolbar">
                  <input v-model="systemFilter.moduleName" placeholder="模块" />
                  <input v-model="systemFilter.operationType" placeholder="操作" />
                  <input v-model="systemFilter.startDate" class="date-input" type="date" aria-label="日志开始日期" />
                  <input v-model="systemFilter.endDate" class="date-input" type="date" aria-label="日志结束日期" />
                  <button class="ghost" @click="searchSystem">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>模块</th><th>操作</th><th>用户ID</th><th>时间</th></tr></thead>
                <tbody>
                  <tr v-for="log in operationLogs" :key="log.id">
                    <td>{{ log.id }}</td>
                    <td>{{ log.moduleName }}</td>
                    <td>{{ log.operationType }}</td>
                    <td>{{ log.userId || '-' }}</td>
                    <td><span class="datetime-text">{{ formatDateTime(log.operatedAt, true) }}</span></td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ operationLogTotal }} 条</p>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>登录日志</h3>
                <div class="toolbar">
                  <input v-model="systemFilter.username" placeholder="账号" />
                  <select v-model="systemFilter.loginResult">
                    <option value="">全部结果</option>
                    <option value="SUCCESS">成功</option>
                    <option value="FAIL">失败</option>
                    <option value="LOGOUT">退出</option>
                  </select>
                  <button class="ghost" @click="searchSystem">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>账号</th><th>用户ID</th><th>结果</th><th>时间</th></tr></thead>
                <tbody>
                  <tr v-for="log in loginLogs" :key="log.id">
                    <td>{{ log.id }}</td>
                    <td>{{ log.username }}</td>
                    <td>{{ log.userId || '-' }}</td>
                    <td>{{ displayValue(log.loginResult) }}</td>
                    <td><span class="datetime-text">{{ formatDateTime(log.loggedAt, true) }}</span></td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ loginLogTotal }} 条</p>
            </article>
          </section>
        </template>
      </section>
    </section>

    <div v-if="profileDialogOpen" class="modal-backdrop" role="presentation" @click.self="closeProfileDialog">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="profile-dialog-title">
        <div class="modal-head">
          <h3 id="profile-dialog-title">个人信息</h3>
          <button class="ghost" type="button" @click="closeProfileDialog">关闭</button>
        </div>
        <div class="profile-dialog-body">
          <section>
            <h4>账号信息</h4>
            <dl class="profile">
              <dt>姓名</dt>
              <dd>{{ user?.realName || '-' }}</dd>
              <dt>账号</dt>
              <dd>{{ user?.username || '-' }}</dd>
              <dt>工号</dt>
              <dd>{{ user?.employeeNo || '-' }}</dd>
              <dt>手机号</dt>
              <dd>{{ user?.mobile || '-' }}</dd>
              <dt>邮箱</dt>
              <dd>{{ user?.email || '-' }}</dd>
              <dt>入职日期</dt>
              <dd>{{ user?.entryDate || '-' }}</dd>
            </dl>
          </section>
          <section>
            <h4>修改密码</h4>
            <form class="form compact" @submit.prevent="handleChangePassword">
              <label>
                <span>旧密码</span>
                <input v-model="passwordForm.oldPassword" type="password" autocomplete="current-password" />
              </label>
              <label>
                <span>新密码</span>
                <input v-model="passwordForm.newPassword" type="password" autocomplete="new-password" />
              </label>
              <div class="modal-actions">
                <button class="ghost" type="button" @click="closeProfileDialog">取消</button>
                <button class="primary" :disabled="loading">保存密码</button>
              </div>
            </form>
          </section>
        </div>
      </section>
    </div>

    <div v-if="departmentDialogOpen" class="modal-backdrop" role="presentation" @click.self="departmentDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="department-dialog-title">
        <div class="modal-head">
          <h3 id="department-dialog-title">{{ editingDepartmentId ? '编辑部门' : '新增部门' }}</h3>
          <button class="ghost" type="button" @click="departmentDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveDepartment">
          <label>
            <span>上级部门</span>
            <select v-model="departmentForm.parentId">
              <option :value="0">无</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                {{ '　'.repeat(dept.level) }}{{ dept.deptName }}
              </option>
            </select>
          </label>
          <label>
            <span>部门名称</span>
            <input v-model="departmentForm.deptName" autocomplete="off" />
          </label>
          <label>
            <span>部门编码</span>
            <input v-model="departmentForm.deptCode" autocomplete="off" />
          </label>
          <label>
            <span>负责人ID</span>
            <input v-model="departmentForm.leaderId" type="number" />
          </label>
          <label>
            <span>状态</span>
            <select v-model="departmentForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="departmentDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingDepartmentId ? '保存部门' : '新增部门' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="positionDialogOpen" class="modal-backdrop" role="presentation" @click.self="positionDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="position-dialog-title">
        <div class="modal-head">
          <h3 id="position-dialog-title">{{ editingPositionId ? '编辑岗位' : '新增岗位' }}</h3>
          <button class="ghost" type="button" @click="positionDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="savePosition">
          <label>
            <span>所属部门</span>
            <select v-model="positionForm.deptId">
              <option value="">请选择</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                {{ '　'.repeat(dept.level) }}{{ dept.deptName }}
              </option>
            </select>
          </label>
          <label>
            <span>岗位名称</span>
            <input v-model="positionForm.positionName" autocomplete="off" />
          </label>
          <label>
            <span>岗位编码</span>
            <input v-model="positionForm.positionCode" autocomplete="off" />
          </label>
          <label>
            <span>状态</span>
            <select v-model="positionForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="positionDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingPositionId ? '保存岗位' : '新增岗位' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="employeeDialogOpen" class="modal-backdrop" role="presentation" @click.self="employeeDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="employee-dialog-title">
        <div class="modal-head">
          <h3 id="employee-dialog-title">{{ editingEmployeeId ? '编辑员工' : '新增员工' }}</h3>
          <button class="ghost" type="button" @click="employeeDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveEmployee">
          <label v-if="!editingEmployeeId">
            <span>工号</span>
            <input v-model="employeeForm.employeeNo" autocomplete="off" />
          </label>
          <label>
            <span>姓名</span>
            <input v-model="employeeForm.realName" autocomplete="off" />
          </label>
          <label>
            <span>手机号</span>
            <input v-model="employeeForm.mobile" type="tel" autocomplete="tel" />
          </label>
          <label>
            <span>邮箱</span>
            <input v-model="employeeForm.email" type="email" autocomplete="email" />
          </label>
          <label>
            <span>部门</span>
            <select v-model="employeeForm.deptId">
              <option value="">请选择</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                {{ '　'.repeat(dept.level) }}{{ dept.deptName }}
              </option>
            </select>
          </label>
          <label>
            <span>岗位</span>
            <select v-model="employeeForm.positionId">
              <option value="">请选择</option>
              <option v-for="position in availablePositions" :key="position.id" :value="position.id">
                {{ position.positionName }}
              </option>
            </select>
          </label>
          <label v-if="!editingEmployeeId">
            <span>入职日期</span>
            <input v-model="employeeForm.entryDate" class="date-input" type="date" />
          </label>
          <label v-if="editingEmployeeId">
            <span>状态</span>
            <select v-model="employeeForm.status">
              <option value="ACTIVE">在职</option>
              <option value="DISABLED">停用</option>
              <option value="RESIGNED">离职</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="employeeDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingEmployeeId ? '保存员工' : '新增员工' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="userDialogOpen" class="modal-backdrop" role="presentation" @click.self="userDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="user-dialog-title">
        <div class="modal-head">
          <h3 id="user-dialog-title">{{ editingUserId ? '编辑用户' : '新增用户' }}</h3>
          <button class="ghost" type="button" @click="userDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveUser">
          <label>
            <span>{{ editingUserId ? '绑定员工' : '选择员工' }}</span>
            <input
              v-if="editingUserId"
              v-model="userForm.employeeId"
              disabled
              type="number"
            />
            <select v-else v-model="userForm.employeeId">
              <option value="">请选择未开通账号的员工</option>
              <option v-for="employee in unboundEmployees" :key="employee.id" :value="employee.id">
                {{ employee.realName }} / {{ employee.employeeNo }} / {{ departmentName(employee.deptId) }}
              </option>
            </select>
          </label>
          <p v-if="!editingUserId" class="muted">
            仅显示在职且未绑定登录账号的员工，共 {{ unboundEmployeeTotal }} 人。
          </p>
          <label>
            <span>账号</span>
            <input v-model="userForm.username" autocomplete="username" />
          </label>
          <label v-if="!editingUserId">
            <span>初始密码</span>
            <input v-model="userForm.password" type="password" autocomplete="new-password" />
          </label>
          <label>
            <span>状态</span>
            <select v-model="userForm.status">
              <option value="ACTIVE">启用</option>
              <option value="LOCKED">锁定</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="form-section">
            <div class="section-title">角色授权</div>
            <p class="muted">选择用户所属角色，用户会通过角色获得对应菜单和功能权限。</p>
            <label v-for="role in sysRoles" :key="role.id" class="checkbox-row">
              <input v-model="userForm.roleIds" type="checkbox" :value="role.id" />
              <span>{{ role.roleName }}（{{ role.roleCode }}）</span>
              <small>{{ displayValue(role.dataScope) }}</small>
            </label>
          </div>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="userDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingUserId ? '保存用户' : '创建用户' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="roleDialogOpen" class="modal-backdrop" role="presentation" @click.self="roleDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="role-dialog-title">
        <div class="modal-head">
          <h3 id="role-dialog-title">{{ editingRoleId ? '编辑角色' : '新增角色' }}</h3>
          <button class="ghost" type="button" @click="roleDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveRole">
          <label>
            <span>角色名称</span>
            <input v-model="roleForm.roleName" autocomplete="off" />
          </label>
          <label v-if="!editingRoleId">
            <span>角色编码</span>
            <input v-model="roleForm.roleCode" autocomplete="off" />
          </label>
          <label>
            <span>数据权限</span>
            <select v-model="roleForm.dataScope">
              <option value="SELF">本人</option>
              <option value="DEPT">本部门</option>
              <option value="DEPT_AND_CHILD">本部门及下级</option>
              <option value="ALL">全部</option>
            </select>
          </label>
          <label>
            <span>状态</span>
            <select v-model="roleForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <fieldset v-if="editingRoleId" class="permission-picker">
            <legend>权限菜单</legend>
            <div v-for="menu in menuTree" :key="menu.id" class="permission-group">
              <label class="checkbox-row">
                <input v-model="roleForm.menuIds" type="checkbox" :value="menu.id" />
                <span>{{ menu.menuName }}</span>
                <small>{{ menu.menuCode }}</small>
              </label>
              <div v-if="menu.children?.length" class="permission-children">
                <label v-for="child in menu.children" :key="child.id" class="checkbox-row">
                  <input v-model="roleForm.menuIds" type="checkbox" :value="child.id" />
                  <span>{{ child.menuName }}</span>
                  <small>{{ child.menuCode }}</small>
                </label>
              </div>
            </div>
          </fieldset>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="roleDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingRoleId ? '保存角色' : '新增角色' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="approvalTypeDialogOpen" class="modal-backdrop" role="presentation" @click.self="approvalTypeDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="approval-type-dialog-title">
        <div class="modal-head">
          <h3 id="approval-type-dialog-title">{{ editingApprovalTypeId ? '编辑审批类型' : '新增审批类型' }}</h3>
          <button class="ghost" type="button" @click="approvalTypeDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveApprovalType">
          <label>
            <span>类型名称</span>
            <input v-model="approvalTypeForm.typeName" autocomplete="off" />
          </label>
          <label v-if="!editingApprovalTypeId">
            <span>类型编码</span>
            <input v-model="approvalTypeForm.typeCode" autocomplete="off" />
          </label>
          <fieldset class="field-picker">
            <legend>申请表单字段</legend>
            <p class="field-hint">选择该审批类型需要填写的信息，提交时系统会自动生成表单配置。</p>
            <label v-for="field in approvalFieldOptions" :key="field.key" class="option-row">
              <input v-model="approvalTypeForm.fieldKeys" type="checkbox" :value="field.key" />
              <span>
                <strong>{{ field.label }}</strong>
                <small>{{ field.description }}</small>
              </span>
            </label>
          </fieldset>
          <label>
            <span>默认审批人</span>
            <select v-model="approvalTypeForm.approverId">
              <option value="">申请人本人</option>
              <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                {{ employee.realName }}（{{ employee.employeeNo }}）
              </option>
            </select>
          </label>
          <label>
            <span>状态</span>
            <select v-model="approvalTypeForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="approvalTypeDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingApprovalTypeId ? '保存类型' : '新增类型' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="approvalSubmitDialogOpen" class="modal-backdrop" role="presentation" @click.self="approvalSubmitDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="approval-submit-dialog-title">
        <div class="modal-head">
          <h3 id="approval-submit-dialog-title">提交审批</h3>
          <button class="ghost" type="button" @click="approvalSubmitDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="submitApproval">
          <label>
            <span>审批类型</span>
            <select v-model="approvalForm.typeId" @change="resetApprovalFormData">
              <option value="">请选择</option>
              <option v-for="type in approvalTypes" :key="type.id" :value="type.id">{{ type.typeName }}</option>
            </select>
          </label>
          <label>
            <span>标题</span>
            <input v-model="approvalForm.title" autocomplete="off" />
          </label>
          <div v-if="selectedApprovalFields.length" class="form-section">
            <div class="section-title">申请信息</div>
            <label v-for="field in selectedApprovalFields" :key="field.key">
              <span>{{ field.label }}</span>
              <input
                v-if="field.key === 'startTime' || field.key === 'endTime'"
                v-model="approvalForm.formData[field.key]"
                class="date-input datetime-input"
                type="datetime-local"
              />
              <input
                v-else-if="field.key === 'amount'"
                v-model="approvalForm.formData[field.key]"
                min="0"
                step="0.01"
                type="number"
              />
              <textarea v-else-if="field.key === 'reason' || field.key === 'remark'" v-model="approvalForm.formData[field.key]"></textarea>
              <input v-else v-model="approvalForm.formData[field.key]" autocomplete="off" />
            </label>
          </div>
          <p v-else class="muted">请选择审批类型后填写申请信息。</p>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="approvalSubmitDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">提交审批</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="attendanceRuleDialogOpen" class="modal-backdrop" role="presentation" @click.self="attendanceRuleDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="attendance-rule-dialog-title">
        <div class="modal-head">
          <h3 id="attendance-rule-dialog-title">维护考勤规则</h3>
          <button class="ghost" type="button" @click="attendanceRuleDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveAttendanceRule">
          <label>
            <span>规则名称</span>
            <input v-model="attendanceRuleForm.ruleName" autocomplete="off" />
          </label>
          <label>
            <span>工作日</span>
            <input v-model="attendanceRuleForm.workDays" />
          </label>
          <label>
            <span>上班时间</span>
            <input v-model="attendanceRuleForm.workStartTime" class="date-input time-input" type="time" />
          </label>
          <label>
            <span>下班时间</span>
            <input v-model="attendanceRuleForm.workEndTime" class="date-input time-input" type="time" />
          </label>
          <fieldset class="field-picker">
            <legend>适用部门</legend>
            <p class="field-hint">勾选该考勤规则覆盖的部门。</p>
            <label v-for="dept in flatDepartments" :key="dept.id" class="checkbox-row">
              <input v-model="attendanceRuleForm.deptScopeIds" type="checkbox" :value="String(dept.id)" />
              <span>{{ dept.deptName }}</span>
              <small>{{ dept.deptCode }}</small>
            </label>
          </fieldset>
          <label>
            <span>状态</span>
            <select v-model="attendanceRuleForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="attendanceRuleDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">保存规则</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="noticeDialogOpen" class="modal-backdrop" role="presentation" @click.self="noticeDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="notice-dialog-title">
        <div class="modal-head">
          <h3 id="notice-dialog-title">{{ editingNoticeId ? '编辑公告' : '新增公告' }}</h3>
          <button class="ghost" type="button" @click="noticeDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveNotice">
          <label>
            <span>标题</span>
            <input v-model="noticeForm.title" autocomplete="off" />
          </label>
          <label>
            <span>类型</span>
            <input v-model="noticeForm.noticeType" autocomplete="off" />
          </label>
          <label>
            <span>内容</span>
            <textarea v-model="noticeForm.content"></textarea>
          </label>
          <label>
            <span>发布范围</span>
            <select v-model="noticeForm.scopeMode">
              <option value="ALL">全员可见</option>
              <option value="DEPT">指定部门</option>
            </select>
          </label>
          <fieldset v-if="noticeForm.scopeMode === 'DEPT'" class="field-picker">
            <legend>可见部门</legend>
            <label v-for="dept in flatDepartments" :key="dept.id" class="checkbox-row">
              <input v-model="noticeForm.scopeDeptIds" type="checkbox" :value="String(dept.id)" />
              <span>{{ dept.deptName }}</span>
              <small>{{ dept.deptCode }}</small>
            </label>
          </fieldset>
          <label>
            <span>发布时间</span>
            <input v-model="noticeForm.publishAt" class="date-input datetime-input" type="datetime-local" />
          </label>
          <label>
            <span>状态</span>
            <select v-model="noticeForm.status">
              <option value="DRAFT">草稿</option>
              <option value="SCHEDULED">定时</option>
              <option value="PUBLISHED">已发布</option>
              <option value="OFFLINE">下线</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="noticeDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingNoticeId ? '保存公告' : '新增公告' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="meetingRoomDialogOpen" class="modal-backdrop" role="presentation" @click.self="meetingRoomDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="meeting-room-dialog-title">
        <div class="modal-head">
          <h3 id="meeting-room-dialog-title">{{ editingMeetingRoomId ? '编辑会议室' : '新增会议室' }}</h3>
          <button class="ghost" type="button" @click="meetingRoomDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveMeetingRoom">
          <label>
            <span>名称</span>
            <input v-model="meetingRoomForm.roomName" autocomplete="off" />
          </label>
          <label v-if="!editingMeetingRoomId">
            <span>编码</span>
            <input v-model="meetingRoomForm.roomCode" autocomplete="off" />
          </label>
          <label>
            <span>位置</span>
            <input v-model="meetingRoomForm.location" autocomplete="off" />
          </label>
          <label>
            <span>容量</span>
            <input v-model="meetingRoomForm.capacity" type="number" />
          </label>
          <label>
            <span>设备</span>
            <input v-model="meetingRoomForm.equipment" autocomplete="off" />
          </label>
          <label>
            <span>状态</span>
            <select v-model="meetingRoomForm.status">
              <option value="ACTIVE">启用</option>
              <option value="DISABLED">停用</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="meetingRoomDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingMeetingRoomId ? '保存会议室' : '新增会议室' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="meetingBookingDialogOpen" class="modal-backdrop" role="presentation" @click.self="meetingBookingDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="meeting-booking-dialog-title">
        <div class="modal-head">
          <h3 id="meeting-booking-dialog-title">预订会议室</h3>
          <button class="ghost" type="button" @click="meetingBookingDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="createMeetingBooking">
          <label>
            <span>会议室</span>
            <select v-model="meetingBookingForm.roomId">
              <option value="">请选择</option>
              <option v-for="room in meetingRooms" :key="room.id" :value="room.id">{{ room.roomName }}</option>
            </select>
          </label>
          <label>
            <span>主题</span>
            <input v-model="meetingBookingForm.subject" autocomplete="off" />
          </label>
          <label>
            <span>开始时间</span>
            <input v-model="meetingBookingForm.startTime" class="date-input datetime-input" type="datetime-local" />
          </label>
          <label>
            <span>结束时间</span>
            <input v-model="meetingBookingForm.endTime" class="date-input datetime-input" type="datetime-local" />
          </label>
          <fieldset class="field-picker">
            <legend>参会人员</legend>
            <label v-for="employee in employees" :key="employee.id" class="checkbox-row">
              <input v-model="meetingBookingForm.participantIds" type="checkbox" :value="String(employee.id)" />
              <span>{{ employee.realName }}</span>
              <small>{{ employee.employeeNo }}</small>
            </label>
          </fieldset>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="meetingBookingDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">提交预订</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="folderDialogOpen" class="modal-backdrop" role="presentation" @click.self="folderDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="folder-dialog-title">
        <div class="modal-head">
          <h3 id="folder-dialog-title">新建文件夹</h3>
          <button class="ghost" type="button" @click="folderDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveFolder">
          <label>
            <span>上级文件夹</span>
            <select v-model="folderForm.parentId">
              <option :value="0">无</option>
              <option v-for="folder in flatFolders" :key="folder.id" :value="folder.id">
                {{ '　'.repeat(folder.level) }}{{ folder.folderName }}
              </option>
            </select>
          </label>
          <label>
            <span>文件夹名称</span>
            <input v-model="folderForm.folderName" autocomplete="off" />
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="folderDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">创建文件夹</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="filePermissionDialogOpen" class="modal-backdrop" role="presentation" @click.self="filePermissionDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="file-permission-dialog-title">
        <div class="modal-head">
          <h3 id="file-permission-dialog-title">文件授权</h3>
          <button class="ghost" type="button" @click="filePermissionDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveFilePermissions">
          <label>
            <span>文件</span>
            <select v-model="filePermissionForm.fileId">
              <option value="">请选择</option>
              <option v-for="file in files" :key="file.id" :value="file.id">{{ file.fileName }}</option>
            </select>
          </label>
          <fieldset class="field-picker">
            <legend>可访问角色</legend>
            <label v-for="role in sysRoles" :key="role.id" class="checkbox-row">
              <input v-model="filePermissionForm.roleIds" type="checkbox" :value="String(role.id)" />
              <span>{{ role.roleName }}</span>
              <small>{{ role.roleCode }}</small>
            </label>
          </fieldset>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="filePermissionDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">保存授权</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="dictItemDialogOpen" class="modal-backdrop" role="presentation" @click.self="dictItemDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="dict-item-dialog-title">
        <div class="modal-head">
          <h3 id="dict-item-dialog-title">新增字典项</h3>
          <button class="ghost" type="button" @click="dictItemDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveDictItem">
          <label>
            <span>字典类型</span>
            <select v-model="systemFilter.selectedDictTypeId">
              <option value="">请选择</option>
              <option v-for="type in dictTypes" :key="type.id" :value="type.id">{{ type.dictName }}</option>
            </select>
          </label>
          <label>
            <span>标签</span>
            <input v-model="dictItemForm.itemLabel" autocomplete="off" />
          </label>
          <label>
            <span>值</span>
            <input v-model="dictItemForm.itemValue" autocomplete="off" />
          </label>
          <label>
            <span>排序</span>
            <input v-model="dictItemForm.sortOrder" type="number" />
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="dictItemDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">保存字典项</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="configDialogOpen" class="modal-backdrop" role="presentation" @click.self="configDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="config-dialog-title">
        <div class="modal-head">
          <h3 id="config-dialog-title">编辑系统配置</h3>
          <button class="ghost" type="button" @click="configDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveConfig">
          <label>
            <span>配置ID</span>
            <input v-model="configForm.id" readonly />
          </label>
          <label>
            <span>配置值</span>
            <input v-model="configForm.configValue" />
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="configDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">更新配置</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="assetDialogOpen" class="modal-backdrop" role="presentation" @click.self="assetDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="asset-dialog-title">
        <div class="modal-head">
          <h3 id="asset-dialog-title">{{ editingAssetId ? '编辑资产' : '新增资产' }}</h3>
          <button class="ghost" type="button" @click="assetDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveAsset">
          <label v-if="!editingAssetId">
            <span>资产编号</span>
            <input v-model="assetForm.assetNo" autocomplete="off" />
          </label>
          <label>
            <span>资产名称</span>
            <input v-model="assetForm.assetName" autocomplete="off" />
          </label>
          <label>
            <span>资产类型</span>
            <input v-model="assetForm.assetType" autocomplete="off" />
          </label>
          <label>
            <span>所属部门</span>
            <select v-model="assetForm.deptId">
              <option value="">请选择</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
            </select>
          </label>
          <label v-if="editingAssetId">
            <span>责任人</span>
            <select v-model="assetForm.responsibleEmployeeId">
              <option value="">未分配</option>
              <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                {{ employee.realName }}（{{ employee.employeeNo }}）
              </option>
            </select>
          </label>
          <label>
            <span>状态</span>
            <select v-model="assetForm.status">
              <option value="IDLE">闲置</option>
              <option value="IN_USE">使用中</option>
              <option value="REPAIRING">维修中</option>
              <option value="SCRAPPED">已报废</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="assetDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">{{ editingAssetId ? '保存资产' : '新增资产' }}</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="assetDetailDialogOpen" class="modal-backdrop" role="presentation" @click.self="assetDetailDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="asset-detail-dialog-title">
        <div class="modal-head">
          <h3 id="asset-detail-dialog-title">资产详情</h3>
          <button class="ghost" type="button" @click="assetDetailDialogOpen = false">关闭</button>
        </div>
        <template v-if="assetDetail?.asset">
          <dl class="detail-grid">
            <div>
              <dt>资产编号</dt>
              <dd>{{ assetDetail.asset.assetNo }}</dd>
            </div>
            <div>
              <dt>资产名称</dt>
              <dd>{{ assetDetail.asset.assetName }}</dd>
            </div>
            <div>
              <dt>资产类型</dt>
              <dd>{{ assetDetail.asset.assetType }}</dd>
            </div>
            <div>
              <dt>当前状态</dt>
              <dd>{{ displayValue(assetDetail.asset.status) }}</dd>
            </div>
            <div>
              <dt>所属部门</dt>
              <dd>{{ assetDetail.asset.deptId || '-' }}</dd>
            </div>
            <div>
              <dt>责任员工</dt>
              <dd>{{ assetDetail.asset.responsibleEmployeeId || '-' }}</dd>
            </div>
          </dl>
          <section class="detail-section">
            <h4>操作记录</h4>
            <div class="timeline-list">
              <div v-for="record in assetDetail.records || []" :key="record.id" class="timeline-item">
                <div>
                  <strong>{{ displayValue(record.operationType) }}</strong>
                  <span>{{ formatDateTime(record.operatedAt) }}</span>
                </div>
                <p>
                  {{ displayValue(record.beforeStatus) }} → {{ displayValue(record.afterStatus) }}
                  <template v-if="record.employeeId"> · 员工 {{ record.employeeId }}</template>
                  <template v-if="record.operatedBy"> · 操作人 {{ record.operatedBy }}</template>
                </p>
              </div>
              <p v-if="!(assetDetail.records || []).length" class="muted">暂无操作记录</p>
            </div>
          </section>
        </template>
      </section>
    </div>

    <div v-if="detailDialogOpen" class="modal-backdrop" role="presentation" @click.self="detailDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="detail-dialog-title">
        <div class="modal-head">
          <h3 id="detail-dialog-title">{{ detailDialogTitle }}</h3>
          <button class="ghost" type="button" @click="detailDialogOpen = false">关闭</button>
        </div>
        <template v-if="detailDialogData?.notice">
          <dl class="detail-grid">
            <div>
              <dt>标题</dt>
              <dd>{{ detailDialogData.notice.title }}</dd>
            </div>
            <div>
              <dt>类型</dt>
              <dd>{{ detailDialogData.notice.noticeType }}</dd>
            </div>
            <div>
              <dt>状态</dt>
              <dd>{{ displayValue(detailDialogData.notice.status) }}</dd>
            </div>
            <div>
              <dt>发布时间</dt>
              <dd>{{ formatDateTime(detailDialogData.notice.publishAt) }}</dd>
            </div>
            <div>
              <dt>创建人</dt>
              <dd>{{ detailDialogData.notice.createdBy || '-' }}</dd>
            </div>
          </dl>
          <section class="detail-section">
            <h4>公告内容</h4>
            <p class="detail-content">{{ detailDialogData.notice.content || '暂无内容' }}</p>
          </section>
          <section class="detail-section">
            <h4>发布范围</h4>
            <div class="tag-list">
              <span v-for="scope in detailDialogData.scope || []" :key="scope.id">
                {{ displayValue(scope.scopeType) }}{{ scope.scopeId ? ` · ${scope.scopeId}` : '' }}
              </span>
              <p v-if="!(detailDialogData.scope || []).length" class="muted">暂无范围配置</p>
            </div>
          </section>
        </template>
        <pre v-else class="json-view">{{ JSON.stringify(detailDialogData, null, 2) }}</pre>
      </section>
    </div>

    <div v-if="alertDialogOpen" class="modal-backdrop modal-backdrop-top" role="presentation" @click.self="closeAlertDialog">
      <section class="modal-panel narrow" role="alertdialog" aria-modal="true" aria-labelledby="alert-dialog-title">
        <div class="modal-head">
          <h3 id="alert-dialog-title">{{ alertDialogTitle }}</h3>
          <button class="ghost" type="button" @click="closeAlertDialog">关闭</button>
        </div>
        <p class="modal-message">{{ alertDialogMessage }}</p>
        <div class="modal-actions">
          <button class="primary" type="button" @click="closeAlertDialog">知道了</button>
        </div>
      </section>
    </div>

    <div v-if="confirmDialogOpen" class="modal-backdrop modal-backdrop-top" role="presentation" @click.self="resolveConfirm(false)">
      <section class="modal-panel narrow" role="dialog" aria-modal="true" aria-labelledby="confirm-dialog-title">
        <div class="modal-head">
          <h3 id="confirm-dialog-title">{{ confirmDialogTitle }}</h3>
          <button class="ghost" type="button" @click="resolveConfirm(false)">关闭</button>
        </div>
        <p class="modal-message">{{ confirmDialogMessage }}</p>
        <div class="modal-actions">
          <button class="ghost" type="button" @click="resolveConfirm(false)">取消</button>
          <button class="primary" type="button" @click="resolveConfirm(true)">确认</button>
        </div>
      </section>
    </div>

    <div v-if="promptDialogOpen" class="modal-backdrop modal-backdrop-top" role="presentation" @click.self="resolvePrompt(false)">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="prompt-dialog-title">
        <div class="modal-head">
          <h3 id="prompt-dialog-title">{{ promptDialogTitle }}</h3>
          <button class="ghost" type="button" @click="resolvePrompt(false)">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="resolvePrompt(true)">
          <label v-for="field in promptDialogFields" :key="field.name">
            <span>{{ field.label }}</span>
            <textarea v-if="field.type === 'textarea'" v-model="field.value"></textarea>
            <select v-else-if="field.type === 'select'" v-model="field.value">
              <option value="">请选择</option>
              <option v-for="option in field.options || []" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
            <input v-else v-model="field.value" :type="field.type || 'text'" />
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="resolvePrompt(false)">取消</button>
            <button class="primary">确认</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="assetActionDialogOpen" class="modal-backdrop" role="presentation" @click.self="assetActionDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="asset-action-dialog-title">
        <div class="modal-head">
          <h3 id="asset-action-dialog-title">资产操作</h3>
          <button class="ghost" type="button" @click="assetActionDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="submitAssetAction">
          <label>
            <span>资产</span>
            <input :value="assetActionForm.assetName" readonly />
          </label>
          <label v-if="assetActionForm.action === 'assign'">
            <span>领用员工</span>
            <select v-model="assetActionForm.employeeId">
              <option value="">请选择</option>
              <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                {{ employee.realName }}（{{ employee.employeeNo }}）
              </option>
            </select>
          </label>
          <label v-if="assetActionForm.action === 'assign'">
            <span>领用部门</span>
            <select v-model="assetActionForm.deptId">
              <option value="">请选择</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
            </select>
          </label>
          <label>
            <span>原因</span>
            <textarea v-model="assetActionForm.reason"></textarea>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="assetActionDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">提交</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="assetCheckDialogOpen" class="modal-backdrop" role="presentation" @click.self="assetCheckDialogOpen = false">
      <section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="asset-check-dialog-title">
        <div class="modal-head">
          <h3 id="asset-check-dialog-title">新增盘点</h3>
          <button class="ghost" type="button" @click="assetCheckDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveAssetCheck">
          <label>
            <span>盘点名称</span>
            <input v-model="assetCheckForm.checkName" autocomplete="off" />
          </label>
          <label>
            <span>盘点部门</span>
            <select v-model="assetCheckForm.deptId">
              <option value="">请选择</option>
              <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">{{ dept.deptName }}</option>
            </select>
          </label>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="assetCheckDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">创建盘点</button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="assetCheckDetailDialogOpen" class="modal-backdrop" role="presentation" @click.self="assetCheckDetailDialogOpen = false">
      <section class="modal-panel large" role="dialog" aria-modal="true" aria-labelledby="asset-check-detail-dialog-title">
        <div class="modal-head">
          <h3 id="asset-check-detail-dialog-title">提交盘点明细</h3>
          <button class="ghost" type="button" @click="assetCheckDetailDialogOpen = false">关闭</button>
        </div>
        <form class="form compact" @submit.prevent="saveAssetCheckDetails">
          <div class="form-summary">
            <article>
              <span>盘点单号</span>
              <strong>{{ assetCheckDetailForm.checkNo || '-' }}</strong>
            </article>
            <article>
              <span>盘点名称</span>
              <strong>{{ assetCheckDetailForm.checkName || '-' }}</strong>
            </article>
            <article>
              <span>部门</span>
              <strong>{{ assetCheckDetailForm.deptId || '-' }}</strong>
            </article>
          </div>
          <div class="detail-table-head">
            <span>盘点资产</span>
            <button class="ghost" type="button" @click="addAssetCheckDetailRow">添加明细</button>
          </div>
          <table class="data-table detail-edit-table">
            <thead>
              <tr>
                <th>资产</th>
                <th>实际状态</th>
                <th>盘点结果</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(detail, index) in assetCheckDetailForm.details" :key="index">
                <td>
                  <select v-model="detail.assetId" aria-label="盘点资产">
                    <option value="">请选择资产</option>
                    <option v-for="asset in assets" :key="asset.id" :value="String(asset.id)">
                      {{ asset.assetNo }} · {{ asset.assetName }}
                    </option>
                  </select>
                </td>
                <td>
                  <select v-model="detail.actualStatus" aria-label="实际状态">
                    <option value="IDLE">闲置</option>
                    <option value="IN_USE">在用</option>
                    <option value="REPAIRING">维修中</option>
                    <option value="SCRAPPED">已报废</option>
                  </select>
                </td>
                <td>
                  <select v-model="detail.result" aria-label="盘点结果">
                    <option value="NORMAL">正常</option>
                    <option value="ABNORMAL">异常</option>
                    <option value="MISSING">盘亏</option>
                  </select>
                </td>
                <td>
                  <button class="text danger" type="button" @click="removeAssetCheckDetailRow(index)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
          <div class="modal-actions">
            <button class="ghost" type="button" @click="assetCheckDetailDialogOpen = false">取消</button>
            <button class="primary" :disabled="loading">提交明细</button>
          </div>
        </form>
      </section>
    </div>
  </main>
</template>
