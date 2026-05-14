<script setup>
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
  username: 'admin',
  password: '123456'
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
  roleIdsText: ''
})
const roleForm = reactive({
  roleName: '',
  roleCode: '',
  dataScope: 'SELF',
  status: 'ACTIVE',
  menuIdsText: ''
})
const approvalTypeForm = reactive({
  typeName: '',
  typeCode: '',
  formSchemaText: '{"fields":[]}',
  flowConfigText: '{"approvers":[2]}',
  status: 'ACTIVE'
})
const approvalForm = reactive({
  typeId: '',
  title: '',
  formDataText: '{}'
})
const attendanceRuleForm = reactive({
  ruleName: '默认考勤规则',
  workDays: '1,2,3,4,5',
  workStartTime: '09:00',
  workEndTime: '18:00',
  deptScopeText: '[1,2,3,4]',
  status: 'ACTIVE'
})
const myAttendanceMonth = ref(new Date().toISOString().slice(0, 7))
const noticeForm = reactive({
  title: '',
  noticeType: '公司通知',
  content: '',
  scopeText: '[{"scopeType":"ALL","scopeId":null}]',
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
  participantIdsText: ''
})
const folderForm = reactive({
  parentId: 0,
  folderName: ''
})
const filePermissionForm = reactive({
  fileId: '',
  permissionsText: '[{"subjectType":"ROLE","subjectId":4,"permissionType":"READ"}]'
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
  detailsText: '[{"assetId":1,"actualStatus":"IN_USE","result":"NORMAL"}]'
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

const isLoggedIn = computed(() => Boolean(getToken() && user.value))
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
  { view: 'assets', title: '资产管理', codes: ['asset:manage'] },
  { view: 'reports', title: '报表统计', codes: ['report:view'] },
  { view: 'system', title: '系统管理', codes: ['system:config', 'system:operation-log', 'system:login-log'] }
]
const permissionCodes = computed(() => new Set(permissions.value.map((permission) => permission.menuCode)))
const visibleMenus = computed(() =>
  viewMenus.filter((menu) => menu.codes.some((code) => permissionCodes.value.has(code)))
)
const canManageApprovals = computed(() => permissionCodes.value.has('approval:manage'))
const pageTitle = computed(() => {
  return viewMenus.find((menu) => menu.view === activeView.value)?.title || '工作台'
})
const availablePositions = computed(() => {
  if (!employeeForm.deptId) return positions.value
  return positions.value.filter((position) => String(position.deptId) === String(employeeForm.deptId))
})

function showError(error) {
  errorMessage.value = error?.message || '操作失败'
  successMessage.value = ''
}

function showSuccess(message) {
  successMessage.value = message
  errorMessage.value = ''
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
  activeView.value = visibleMenus.value[0]?.view || 'dashboard'
  await Promise.all([loadDashboard(), loadTodos()])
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
  const [rulesData, myData, dailyData] = await Promise.all([
    getAttendanceRulesApi({ page: 1, pageSize: 50 }),
    getMyAttendanceApi({ month: myAttendanceMonth.value }),
    getAttendanceDailyApi({
      page: 1,
      pageSize: 50,
      deptId: attendanceFilter.deptId,
      employeeId: attendanceFilter.employeeId,
      startDate: attendanceFilter.startDate,
      endDate: attendanceFilter.endDate
    })
  ])
  attendanceRules.value = rulesData.ruleList || []
  attendanceRuleTotal.value = rulesData.total || 0
  myAttendance.value = myData.dailyList || []
  attendanceDaily.value = dailyData.dailyList || []
  attendanceDailyTotal.value = dailyData.total || 0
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
  const [assetData, checkData] = await Promise.all([
    getAssetsApi({ page: 1, pageSize: 50, ...assetFilter }),
    getAssetChecksApi({ page: 1, pageSize: 50, ...assetCheckFilter })
  ])
  assets.value = assetData.assetList || []
  assetTotal.value = assetData.total || 0
  assetChecks.value = checkData.checkList || []
  assetCheckTotal.value = checkData.total || 0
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
  loading.value = true
  errorMessage.value = ''
  try {
    const data = await loginApi(loginForm)
    setToken(data.token)
    user.value = data.userInfo
    await Promise.all([loadCurrentUser(), loadDashboard(), loadTodos()])
    activeView.value = visibleMenus.value[0]?.view || 'dashboard'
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
  user.value = null
  roles.value = []
  permissions.value = []
  overview.value = null
  todos.value = []
  employees.value = []
  activeView.value = 'dashboard'
  showSuccess('已退出登录')
}

async function handleChangePassword() {
  loading.value = true
  try {
    await changePasswordApi(passwordForm)
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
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

function editDepartment(dept) {
  editingDepartmentId.value = dept.id
  departmentForm.parentId = dept.parentId
  departmentForm.deptName = dept.deptName
  departmentForm.deptCode = dept.deptCode
  departmentForm.leaderId = dept.leaderId || ''
  departmentForm.status = dept.status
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
    await loadDepartments()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeDepartment(id) {
  if (!window.confirm('确认删除该部门？')) {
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

function editPosition(position) {
  editingPositionId.value = position.id
  positionForm.deptId = position.deptId
  positionForm.positionName = position.positionName
  positionForm.positionCode = position.positionCode
  positionForm.status = position.status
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
    await loadPositions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removePosition(id) {
  if (!window.confirm('确认删除该岗位？')) {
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
    await loadEmployees()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function resignEmployee(employee) {
  if (!window.confirm(`确认将 ${employee.realName} 办理离职？`)) {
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
  userForm.roleIdsText = ''
}

function editUser(row) {
  editingUserId.value = row.id
  userForm.employeeId = row.employeeId
  userForm.username = row.username
  userForm.status = row.status
  userForm.password = ''
  userForm.roleIdsText = ''
}

async function saveUser() {
  loading.value = true
  try {
    if (editingUserId.value) {
      await updateUserApi(editingUserId.value, { username: userForm.username, status: userForm.status })
      if (userForm.roleIdsText.trim()) {
        await assignUserRolesApi(editingUserId.value, { roleIds: parseIds(userForm.roleIdsText) })
      }
      showSuccess('用户已更新')
    } else {
      await createUserApi({
        employeeId: Number(userForm.employeeId),
        username: userForm.username,
        password: userForm.password,
        status: userForm.status
      })
      showSuccess('用户已创建')
    }
    resetUserForm()
    await loadPermissions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function resetPassword(row) {
  const password = window.prompt('请输入新密码', '123456')
  if (!password) return
  loading.value = true
  try {
    await resetUserPasswordApi(row.id, { password })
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
  roleForm.menuIdsText = ''
}

function editRole(row) {
  editingRoleId.value = row.id
  roleForm.roleName = row.roleName
  roleForm.roleCode = row.roleCode
  roleForm.dataScope = row.dataScope
  roleForm.status = row.status
  roleForm.menuIdsText = ''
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
      if (roleForm.menuIdsText.trim()) {
        await assignRoleMenusApi(editingRoleId.value, { menuIds: parseIds(roleForm.menuIdsText) })
      }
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
    await loadPermissions()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeRole(id) {
  if (!window.confirm('确认删除该角色？')) return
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

function resetApprovalTypeForm() {
  editingApprovalTypeId.value = null
  approvalTypeForm.typeName = ''
  approvalTypeForm.typeCode = ''
  approvalTypeForm.formSchemaText = '{"fields":[]}'
  approvalTypeForm.flowConfigText = '{"approvers":[2]}'
  approvalTypeForm.status = 'ACTIVE'
}

function editApprovalType(row) {
  editingApprovalTypeId.value = row.id
  approvalTypeForm.typeName = row.typeName
  approvalTypeForm.typeCode = row.typeCode
  approvalTypeForm.formSchemaText = JSON.stringify(row.formSchema || {}, null, 2)
  approvalTypeForm.flowConfigText = JSON.stringify(row.flowConfig || {}, null, 2)
  approvalTypeForm.status = row.status
}

async function saveApprovalType() {
  loading.value = true
  try {
    const payload = {
      typeName: approvalTypeForm.typeName,
      typeCode: approvalTypeForm.typeCode,
      formSchema: parseJson(approvalTypeForm.formSchemaText),
      flowConfig: parseJson(approvalTypeForm.flowConfigText),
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
    await loadApprovalTypes()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeApprovalType(id) {
  if (!window.confirm('确认删除该审批类型？')) return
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
      formData: parseJson(approvalForm.formDataText)
    })
    approvalForm.title = ''
    approvalForm.formDataText = '{}'
    await Promise.all([loadApprovals(), loadDashboard(), loadTodos()])
    showSuccess('审批已提交')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function showApprovalDetail(id) {
  loading.value = true
  try {
    approvalDetail.value = await getApprovalDetailApi(id)
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleApprovalAction(action, row) {
  const comment = window.prompt('请输入处理意见', '')
  if (comment === null) return
  loading.value = true
  try {
    if (action === 'approve') await approveApprovalApi(row.id, { comment })
    if (action === 'reject') await rejectApprovalApi(row.id, { comment })
    if (action === 'withdraw') await withdrawApprovalApi(row.id, { comment })
    await loadApprovals()
    showSuccess('审批已处理')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function handleTransfer(row) {
  const targetEmployeeId = window.prompt('请输入转交员工ID', '')
  if (!targetEmployeeId) return
  const comment = window.prompt('请输入转交意见', '') || ''
  loading.value = true
  try {
    await transferApprovalApi(row.id, { targetEmployeeId: Number(targetEmployeeId), comment })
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
      deptScope: parseJson(attendanceRuleForm.deptScopeText, []),
      status: attendanceRuleForm.status
    })
    await loadAttendancePage()
    showSuccess('考勤规则已保存')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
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
  const status = window.prompt('请输入考勤状态', row.status)
  if (!status) return
  const reason = window.prompt('请输入修正原因', '') || ''
  loading.value = true
  try {
    await correctAttendanceDailyApi(row.id, { status, reason })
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
  noticeForm.scopeText = '[{"scopeType":"ALL","scopeId":null}]'
  noticeForm.publishAt = ''
  noticeForm.status = 'DRAFT'
}

async function editNotice(row) {
  loading.value = true
  try {
    const detail = await getNoticeDetailApi(row.id)
    editingNoticeId.value = row.id
    noticeForm.title = detail.notice.title
    noticeForm.noticeType = detail.notice.noticeType
    noticeForm.content = detail.notice.content
    noticeForm.scopeText = JSON.stringify(detail.scope || [], null, 2)
    noticeForm.publishAt = detail.notice.publishAt ? detail.notice.publishAt.slice(0, 16) : ''
    noticeForm.status = detail.notice.status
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
      scope: parseJson(noticeForm.scopeText, []),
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
    await Promise.all([loadNoticePage(), loadDashboard()])
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeNotice(id) {
  if (!window.confirm('确认删除该公告？')) return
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

function editMeetingRoom(row) {
  editingMeetingRoomId.value = row.id
  meetingRoomForm.roomName = row.roomName
  meetingRoomForm.roomCode = row.roomCode
  meetingRoomForm.location = row.location || ''
  meetingRoomForm.capacity = row.capacity
  meetingRoomForm.equipment = row.equipment || ''
  meetingRoomForm.status = row.status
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
    await loadMeetingPage()
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function removeMeetingRoom(id) {
  if (!window.confirm('确认删除该会议室？')) return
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
      participantIds: parseIds(meetingBookingForm.participantIdsText)
    })
    meetingBookingForm.subject = ''
    meetingBookingForm.startTime = ''
    meetingBookingForm.endTime = ''
    meetingBookingForm.participantIdsText = ''
    await loadMeetingPage()
    showSuccess('会议室已预订')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function cancelMeetingBooking(row) {
  const cancelReason = window.prompt('请输入取消原因', '') || ''
  loading.value = true
  try {
    await cancelMeetingBookingApi(row.id, { cancelReason })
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
    await loadFilePage()
    showSuccess('文件夹已创建')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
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
  if (!window.confirm('确认删除该文件？')) return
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
  filePermissionForm.permissionsText = '[{"subjectType":"ROLE","subjectId":4,"permissionType":"READ"}]'
}

async function saveFilePermissions() {
  loading.value = true
  try {
    await saveFilePermissionsApi(filePermissionForm.fileId, {
      permissions: parseJson(filePermissionForm.permissionsText, [])
    })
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

function editAsset(row) {
  editingAssetId.value = row.id
  assetForm.assetNo = row.assetNo
  assetForm.assetName = row.assetName
  assetForm.assetType = row.assetType
  assetForm.status = row.status
  assetForm.deptId = row.deptId || ''
  assetForm.responsibleEmployeeId = row.responsibleEmployeeId || ''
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
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function operateAsset(action, row) {
  const employeeId = action === 'assign' ? window.prompt('请输入领用员工ID', row.responsibleEmployeeId || '') : ''
  if (action === 'assign' && !employeeId) return
  const deptId = action === 'assign' ? window.prompt('请输入部门ID', row.deptId || '') : ''
  const reason = window.prompt('请输入原因', '') || ''
  loading.value = true
  try {
    const payload = {
      employeeId: employeeId ? Number(employeeId) : null,
      deptId: deptId ? Number(deptId) : null,
      reason
    }
    if (action === 'assign') await assignAssetApi(row.id, payload)
    if (action === 'return') await returnAssetApi(row.id, { reason })
    if (action === 'repair') await repairAssetApi(row.id, { reason })
    if (action === 'scrap') await scrapAssetApi(row.id, { reason })
    await loadAssetPage()
    showSuccess('资产操作完成')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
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
    await loadAssetPage()
    showSuccess('盘点已创建')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

async function saveAssetCheckDetails() {
  loading.value = true
  try {
    await submitAssetCheckDetailsApi(assetCheckDetailForm.checkId, {
      details: parseJson(assetCheckDetailForm.detailsText, [])
    })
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
    await loadDictItems()
    showSuccess('字典项已保存')
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

function editConfig(row) {
  configForm.id = row.id
  configForm.configValue = row.configValue || ''
}

async function saveConfig() {
  if (!configForm.id) {
    showError(new Error('请选择配置'))
    return
  }
  loading.value = true
  try {
    await updateConfigApi(configForm.id, { configValue: configForm.configValue })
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
  if (!getToken()) {
    return
  }
  loading.value = true
  try {
    await refreshAll()
  } catch {
    clearToken()
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="app-shell">
    <section v-if="!isLoggedIn" class="login-page">
      <div class="login-panel">
        <h1>办公管理系统</h1>
        <form class="form" @submit.prevent="handleLogin">
          <label>
            <span>账号</span>
            <input v-model="loginForm.username" autocomplete="username" />
          </label>
          <label>
            <span>密码</span>
            <input v-model="loginForm.password" type="password" autocomplete="current-password" />
          </label>
          <button class="primary" :disabled="loading">
            {{ loading ? '登录中' : '登录' }}
          </button>
        </form>
        <p v-if="errorMessage" class="message error">{{ errorMessage }}</p>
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
          <button class="ghost" @click="handleLogout">退出</button>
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
                <span>{{ notice.noticeType }} · {{ notice.publishAt || '未发布' }}</span>
              </li>
            </ul>
          </article>

          <article class="panel">
            <h3>账号信息</h3>
            <dl class="profile">
              <dt>工号</dt>
              <dd>{{ user.employeeNo }}</dd>
              <dt>手机号</dt>
              <dd>{{ user.mobile }}</dd>
              <dt>邮箱</dt>
              <dd>{{ user.email || '-' }}</dd>
              <dt>入职日期</dt>
              <dd>{{ user.entryDate }}</dd>
            </dl>
          </article>

          <article class="panel">
            <h3>修改密码</h3>
            <form class="form compact" @submit.prevent="handleChangePassword">
              <label>
                <span>旧密码</span>
                <input v-model="passwordForm.oldPassword" type="password" />
              </label>
              <label>
                <span>新密码</span>
                <input v-model="passwordForm.newPassword" type="password" />
              </label>
              <button class="primary" :disabled="loading">保存</button>
            </form>
          </article>
          </section>
        </template>

        <template v-else-if="activeView === 'organization'">
          <section class="grid">
            <article class="panel">
              <div class="panel-head">
                <h3>部门维护</h3>
                <button class="ghost" @click="resetDepartmentForm">清空</button>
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
                  <input v-model="departmentForm.deptName" />
                </label>
                <label>
                  <span>部门编码</span>
                  <input v-model="departmentForm.deptCode" />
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
                <button class="primary" :disabled="loading">
                  {{ editingDepartmentId ? '保存部门' : '新增部门' }}
                </button>
              </form>
            </article>

            <article class="panel">
              <h3>部门树</h3>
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

            <article class="panel">
              <div class="panel-head">
                <h3>岗位维护</h3>
                <button class="ghost" @click="resetPositionForm">清空</button>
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
                  <input v-model="positionForm.positionName" />
                </label>
                <label>
                  <span>岗位编码</span>
                  <input v-model="positionForm.positionCode" />
                </label>
                <label>
                  <span>状态</span>
                  <select v-model="positionForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                </label>
                <button class="primary" :disabled="loading">
                  {{ editingPositionId ? '保存岗位' : '新增岗位' }}
                </button>
              </form>
            </article>

            <article class="panel">
              <div class="panel-head">
                <h3>岗位列表</h3>
                <select v-model="selectedDeptId" @change="handleDeptFilterChange">
                  <option value="">全部部门</option>
                  <option v-for="dept in flatDepartments" :key="dept.id" :value="dept.id">
                    {{ '　'.repeat(dept.level) }}{{ dept.deptName }}
                  </option>
                </select>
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
            <article class="panel">
              <div class="panel-head">
                <h3>员工维护</h3>
                <button class="ghost" @click="resetEmployeeForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveEmployee">
                <label v-if="!editingEmployeeId">
                  <span>工号</span>
                  <input v-model="employeeForm.employeeNo" />
                </label>
                <label>
                  <span>姓名</span>
                  <input v-model="employeeForm.realName" />
                </label>
                <label>
                  <span>手机号</span>
                  <input v-model="employeeForm.mobile" />
                </label>
                <label>
                  <span>邮箱</span>
                  <input v-model="employeeForm.email" />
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
                  <input v-model="employeeForm.entryDate" type="date" />
                </label>
                <label v-if="editingEmployeeId">
                  <span>状态</span>
                  <select v-model="employeeForm.status">
                    <option value="ACTIVE">在职</option>
                    <option value="DISABLED">停用</option>
                    <option value="RESIGNED">离职</option>
                  </select>
                </label>
                <button class="primary" :disabled="loading">
                  {{ editingEmployeeId ? '保存员工' : '新增员工' }}
                </button>
              </form>
            </article>

            <article class="panel wide">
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
            <article class="panel">
              <div class="panel-head">
                <h3>用户维护</h3>
                <button class="ghost" @click="resetUserForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveUser">
                <label>
                  <span>员工ID</span>
                  <input v-model="userForm.employeeId" :disabled="Boolean(editingUserId)" type="number" />
                </label>
                <label>
                  <span>账号</span>
                  <input v-model="userForm.username" />
                </label>
                <label v-if="!editingUserId">
                  <span>初始密码</span>
                  <input v-model="userForm.password" type="password" />
                </label>
                <label>
                  <span>状态</span>
                  <select v-model="userForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="LOCKED">锁定</option>
                    <option value="DISABLED">停用</option>
                  </select>
                </label>
                <label v-if="editingUserId">
                  <span>角色ID</span>
                  <input v-model="userForm.roleIdsText" placeholder="多个用英文逗号分隔" />
                </label>
                <button class="primary" :disabled="loading">{{ editingUserId ? '保存用户' : '创建用户' }}</button>
              </form>
            </article>

            <article class="panel">
              <div class="panel-head">
                <h3>角色维护</h3>
                <button class="ghost" @click="resetRoleForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveRole">
                <label>
                  <span>角色名称</span>
                  <input v-model="roleForm.roleName" />
                </label>
                <label v-if="!editingRoleId">
                  <span>角色编码</span>
                  <input v-model="roleForm.roleCode" />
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
                <label v-if="editingRoleId">
                  <span>菜单ID</span>
                  <input v-model="roleForm.menuIdsText" placeholder="多个用英文逗号分隔" />
                </label>
                <button class="primary" :disabled="loading">{{ editingRoleId ? '保存角色' : '新增角色' }}</button>
              </form>
            </article>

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
                  <button class="ghost" @click="searchPermissions">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>员工ID</th><th>账号</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in sysUsers" :key="row.id">
                    <td>{{ row.id }}</td><td>{{ row.employeeId }}</td><td>{{ row.username }}</td><td>{{ row.status }}</td>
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
              <h3>角色列表</h3>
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
              <h3>菜单树</h3>
              <ul class="menu-tree">
                <li v-for="menu in menuTree" :key="menu.id">
                  <strong>{{ menu.id }} · {{ menu.menuName }}</strong>
                  <span>{{ menu.menuCode }}</span>
                  <ul v-if="menu.children?.length">
                    <li v-for="child in menu.children" :key="child.id">
                      <strong>{{ child.id }} · {{ child.menuName }}</strong>
                      <span>{{ child.menuCode }}</span>
                    </li>
                  </ul>
                </li>
              </ul>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'approvals'">
          <section class="grid">
            <article class="panel">
              <div class="panel-head">
                <h3>审批类型维护</h3>
                <button class="ghost" @click="resetApprovalTypeForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveApprovalType">
                <label>
                  <span>类型名称</span>
                  <input v-model="approvalTypeForm.typeName" />
                </label>
                <label v-if="!editingApprovalTypeId">
                  <span>类型编码</span>
                  <input v-model="approvalTypeForm.typeCode" />
                </label>
                <label>
                  <span>表单配置 JSON</span>
                  <textarea v-model="approvalTypeForm.formSchemaText"></textarea>
                </label>
                <label>
                  <span>流程配置 JSON</span>
                  <textarea v-model="approvalTypeForm.flowConfigText"></textarea>
                </label>
                <label>
                  <span>状态</span>
                  <select v-model="approvalTypeForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                </label>
                <button class="primary" :disabled="loading">
                  {{ editingApprovalTypeId ? '保存类型' : '新增类型' }}
                </button>
              </form>
            </article>

            <article class="panel">
              <h3>提交审批</h3>
              <form class="form compact" @submit.prevent="submitApproval">
                <label>
                  <span>审批类型</span>
                  <select v-model="approvalForm.typeId">
                    <option value="">请选择</option>
                    <option v-for="type in approvalTypes" :key="type.id" :value="type.id">
                      {{ type.typeName }}
                    </option>
                  </select>
                </label>
                <label>
                  <span>标题</span>
                  <input v-model="approvalForm.title" />
                </label>
                <label>
                  <span>申请数据 JSON</span>
                  <textarea v-model="approvalForm.formDataText"></textarea>
                </label>
                <button class="primary" :disabled="loading">提交审批</button>
              </form>
            </article>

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
                  <input v-model="approvalFilter.applicantId" placeholder="申请人ID" />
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
                      <button v-if="row.status === 'PROCESSING'" class="text" @click="handleApprovalAction('approve', row)">同意</button>
                      <button v-if="row.status === 'PROCESSING'" class="text danger" @click="handleApprovalAction('reject', row)">驳回</button>
                      <button v-if="row.status === 'PROCESSING'" class="text" @click="handleApprovalAction('withdraw', row)">撤回</button>
                      <button v-if="row.status === 'PROCESSING'" class="text" @click="handleTransfer(row)">转交</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ approvalTotal }} 条</p>
            </article>

            <article v-if="approvalDetail" class="panel wide">
              <div class="panel-head">
                <h3>审批详情</h3>
                <button class="ghost" @click="approvalDetail = null">关闭</button>
              </div>
              <pre class="json-view">{{ JSON.stringify(approvalDetail, null, 2) }}</pre>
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

            <article class="panel">
              <h3>规则维护</h3>
              <form class="form compact" @submit.prevent="saveAttendanceRule">
                <label>
                  <span>规则名称</span>
                  <input v-model="attendanceRuleForm.ruleName" />
                </label>
                <label>
                  <span>工作日</span>
                  <input v-model="attendanceRuleForm.workDays" />
                </label>
                <label>
                  <span>上班时间</span>
                  <input v-model="attendanceRuleForm.workStartTime" type="time" />
                </label>
                <label>
                  <span>下班时间</span>
                  <input v-model="attendanceRuleForm.workEndTime" type="time" />
                </label>
                <label>
                  <span>适用部门 JSON</span>
                  <textarea v-model="attendanceRuleForm.deptScopeText"></textarea>
                </label>
                <label>
                  <span>状态</span>
                  <select v-model="attendanceRuleForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                </label>
                <button class="primary" :disabled="loading">保存规则</button>
              </form>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>考勤规则</h3>
                <span class="muted">共 {{ attendanceRuleTotal }} 条</span>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>名称</th><th>工作日</th><th>上班</th><th>下班</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="rule in attendanceRules" :key="rule.id">
                    <td>{{ rule.id }}</td>
                    <td>{{ rule.ruleName }}</td>
                    <td>{{ rule.workDays }}</td>
                    <td>{{ rule.workStartTime }}</td>
                    <td>{{ rule.workEndTime }}</td>
                    <td>{{ rule.status }}</td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>我的考勤</h3>
                <div class="toolbar">
                  <input v-model="myAttendanceMonth" type="month" />
                  <button class="ghost" @click="searchAttendance">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>日期</th><th>上班</th><th>下班</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="row in myAttendance" :key="row.id">
                    <td>{{ row.attendanceDate }}</td>
                    <td>{{ row.onDutyTime || '-' }}</td>
                    <td>{{ row.offDutyTime || '-' }}</td>
                    <td>{{ row.status }}</td>
                  </tr>
                </tbody>
              </table>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>考勤统计</h3>
                <div class="toolbar">
                  <input v-model="attendanceFilter.deptId" placeholder="部门ID" />
                  <input v-model="attendanceFilter.employeeId" placeholder="员工ID" />
                  <input v-model="attendanceFilter.startDate" type="date" />
                  <input v-model="attendanceFilter.endDate" type="date" />
                  <button class="ghost" @click="searchAttendance">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>员工ID</th><th>部门ID</th><th>日期</th><th>上班</th><th>下班</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="row in attendanceDaily" :key="row.id">
                    <td>{{ row.employeeId }}</td>
                    <td>{{ row.deptId }}</td>
                    <td>{{ row.attendanceDate }}</td>
                    <td>{{ row.onDutyTime || '-' }}</td>
                    <td>{{ row.offDutyTime || '-' }}</td>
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
            <article class="panel">
              <div class="panel-head">
                <h3>公告维护</h3>
                <button class="ghost" @click="resetNoticeForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveNotice">
                <label>
                  <span>标题</span>
                  <input v-model="noticeForm.title" />
                </label>
                <label>
                  <span>类型</span>
                  <input v-model="noticeForm.noticeType" />
                </label>
                <label>
                  <span>内容</span>
                  <textarea v-model="noticeForm.content"></textarea>
                </label>
                <label>
                  <span>范围 JSON</span>
                  <textarea v-model="noticeForm.scopeText"></textarea>
                </label>
                <label>
                  <span>发布时间</span>
                  <input v-model="noticeForm.publishAt" type="datetime-local" />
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
                <button class="primary" :disabled="loading">{{ editingNoticeId ? '保存公告' : '新增公告' }}</button>
              </form>
            </article>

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
                    <td>{{ row.publishAt || '-' }}</td>
                    <td class="actions">
                      <button class="text" @click="showNoticeDetail(row.id)">详情</button>
                      <button class="text" @click="editNotice(row)">编辑</button>
                      <button class="text" @click="confirmNoticeRead(row.id)">已读</button>
                      <button class="text danger" @click="removeNotice(row.id)">删除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ noticeTotal }} 条</p>
            </article>

            <article v-if="noticeDetail" class="panel wide">
              <div class="panel-head">
                <h3>公告详情</h3>
                <button class="ghost" @click="noticeDetail = null">关闭</button>
              </div>
              <pre class="json-view">{{ JSON.stringify(noticeDetail, null, 2) }}</pre>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'meetings'">
          <section class="grid">
            <article class="panel">
              <div class="panel-head">
                <h3>会议室维护</h3>
                <button class="ghost" @click="resetMeetingRoomForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveMeetingRoom">
                <label>
                  <span>名称</span>
                  <input v-model="meetingRoomForm.roomName" />
                </label>
                <label v-if="!editingMeetingRoomId">
                  <span>编码</span>
                  <input v-model="meetingRoomForm.roomCode" />
                </label>
                <label>
                  <span>位置</span>
                  <input v-model="meetingRoomForm.location" />
                </label>
                <label>
                  <span>容量</span>
                  <input v-model="meetingRoomForm.capacity" type="number" />
                </label>
                <label>
                  <span>设备</span>
                  <input v-model="meetingRoomForm.equipment" />
                </label>
                <label>
                  <span>状态</span>
                  <select v-model="meetingRoomForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="DISABLED">停用</option>
                  </select>
                </label>
                <button class="primary" :disabled="loading">{{ editingMeetingRoomId ? '保存会议室' : '新增会议室' }}</button>
              </form>
            </article>

            <article class="panel">
              <h3>预订会议室</h3>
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
                  <input v-model="meetingBookingForm.subject" />
                </label>
                <label>
                  <span>开始时间</span>
                  <input v-model="meetingBookingForm.startTime" type="datetime-local" />
                </label>
                <label>
                  <span>结束时间</span>
                  <input v-model="meetingBookingForm.endTime" type="datetime-local" />
                </label>
                <label>
                  <span>参会人ID</span>
                  <input v-model="meetingBookingForm.participantIdsText" placeholder="多个用英文逗号分隔" />
                </label>
                <button class="primary" :disabled="loading">提交预订</button>
              </form>
            </article>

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
                      <button class="text" @click="editMeetingRoom(room)">编辑</button>
                      <button class="text danger" @click="removeMeetingRoom(room.id)">删除</button>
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
                  <input v-model="meetingCalendarFilter.startDate" type="date" />
                  <input v-model="meetingCalendarFilter.endDate" type="date" />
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
                    <td>{{ booking.startTime }}</td>
                    <td>{{ booking.endTime }}</td>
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
              <h3>新建文件夹</h3>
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
                  <input v-model="folderForm.folderName" />
                </label>
                <button class="primary" :disabled="loading">创建文件夹</button>
              </form>
            </article>

            <article class="panel">
              <h3>文件授权</h3>
              <form class="form compact" @submit.prevent="saveFilePermissions">
                <label>
                  <span>文件ID</span>
                  <input v-model="filePermissionForm.fileId" />
                </label>
                <label>
                  <span>授权 JSON</span>
                  <textarea v-model="filePermissionForm.permissionsText"></textarea>
                </label>
                <button class="primary" :disabled="loading">保存授权</button>
              </form>
            </article>

            <article class="panel">
              <h3>文件夹树</h3>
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
                      <button class="text" @click="editFilePermissions(file)">授权</button>
                      <button class="text danger" @click="removeFile(file.id)">删除</button>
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
            <article class="panel">
              <div class="panel-head">
                <h3>资产维护</h3>
                <button class="ghost" @click="resetAssetForm">清空</button>
              </div>
              <form class="form compact" @submit.prevent="saveAsset">
                <label v-if="!editingAssetId">
                  <span>资产编号</span>
                  <input v-model="assetForm.assetNo" />
                </label>
                <label>
                  <span>资产名称</span>
                  <input v-model="assetForm.assetName" />
                </label>
                <label>
                  <span>资产类型</span>
                  <input v-model="assetForm.assetType" />
                </label>
                <label>
                  <span>部门ID</span>
                  <input v-model="assetForm.deptId" />
                </label>
                <label v-if="editingAssetId">
                  <span>责任人ID</span>
                  <input v-model="assetForm.responsibleEmployeeId" />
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
                <button class="primary" :disabled="loading">{{ editingAssetId ? '保存资产' : '新增资产' }}</button>
              </form>
            </article>

            <article class="panel">
              <h3>资产盘点</h3>
              <form class="form compact" @submit.prevent="saveAssetCheck">
                <label>
                  <span>盘点名称</span>
                  <input v-model="assetCheckForm.checkName" />
                </label>
                <label>
                  <span>部门ID</span>
                  <input v-model="assetCheckForm.deptId" />
                </label>
                <button class="primary" :disabled="loading">创建盘点</button>
              </form>
              <form class="form compact" @submit.prevent="saveAssetCheckDetails">
                <label>
                  <span>盘点ID</span>
                  <input v-model="assetCheckDetailForm.checkId" />
                </label>
                <label>
                  <span>明细 JSON</span>
                  <textarea v-model="assetCheckDetailForm.detailsText"></textarea>
                </label>
                <button class="ghost" :disabled="loading">提交明细</button>
              </form>
            </article>

            <article class="panel wide">
              <div class="panel-head">
                <h3>资产列表</h3>
                <div class="toolbar">
                  <input v-model="assetFilter.keyword" placeholder="编号/名称" />
                  <input v-model="assetFilter.assetType" placeholder="类型" />
                  <input v-model="assetFilter.deptId" placeholder="部门ID" />
                  <select v-model="assetFilter.status">
                    <option value="">全部状态</option>
                    <option value="IDLE">闲置</option>
                    <option value="IN_USE">使用中</option>
                    <option value="REPAIRING">维修中</option>
                    <option value="SCRAPPED">已报废</option>
                  </select>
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
                    <td>{{ asset.status }}</td>
                    <td class="actions">
                      <button class="text" @click="showAssetDetail(asset.id)">详情</button>
                      <button class="text" @click="editAsset(asset)">编辑</button>
                      <button class="text" @click="operateAsset('assign', asset)">领用</button>
                      <button class="text" @click="operateAsset('return', asset)">归还</button>
                      <button class="text" @click="operateAsset('repair', asset)">维修</button>
                      <button class="text danger" @click="operateAsset('scrap', asset)">报废</button>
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
                  <input v-model="assetCheckFilter.deptId" placeholder="部门ID" />
                  <select v-model="assetCheckFilter.status">
                    <option value="">全部状态</option>
                    <option value="PROCESSING">盘点中</option>
                    <option value="COMPLETED">已完成</option>
                  </select>
                  <button class="ghost" @click="searchAssets">查询</button>
                </div>
              </div>
              <table class="data-table">
                <thead><tr><th>ID</th><th>编号</th><th>名称</th><th>部门</th><th>状态</th></tr></thead>
                <tbody>
                  <tr v-for="check in assetChecks" :key="check.id">
                    <td>{{ check.id }}</td>
                    <td>{{ check.checkNo }}</td>
                    <td>{{ check.checkName }}</td>
                    <td>{{ check.deptId }}</td>
                    <td>{{ check.status }}</td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ assetCheckTotal }} 条</p>
            </article>

            <article v-if="assetDetail" class="panel wide">
              <div class="panel-head">
                <h3>资产详情</h3>
                <button class="ghost" @click="assetDetail = null">关闭</button>
              </div>
              <pre class="json-view">{{ JSON.stringify(assetDetail, null, 2) }}</pre>
            </article>
          </section>
        </template>
        <template v-else-if="activeView === 'reports'">
          <section class="panel">
            <div class="panel-head">
              <h3>统计筛选</h3>
              <button class="ghost" @click="searchReports">刷新</button>
            </div>
            <div class="toolbar report-filter">
              <input v-model="reportFilter.deptId" placeholder="部门ID" />
              <input v-model="reportFilter.month" type="month" />
              <input v-model="reportFilter.startDate" type="date" />
              <input v-model="reportFilter.endDate" type="date" />
              <input v-model="reportFilter.typeId" placeholder="审批类型ID" />
              <input v-model="reportFilter.assetType" placeholder="资产类型" />
            </div>
          </section>

          <section class="stats">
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

          <section class="grid">
            <article class="panel">
              <h3>员工统计</h3>
              <pre class="json-view">{{ JSON.stringify(employeeStats, null, 2) }}</pre>
            </article>
            <article class="panel">
              <h3>考勤统计</h3>
              <pre class="json-view">{{ JSON.stringify(attendanceStats, null, 2) }}</pre>
            </article>
            <article class="panel">
              <h3>审批统计</h3>
              <pre class="json-view">{{ JSON.stringify(approvalStats, null, 2) }}</pre>
            </article>
            <article class="panel">
              <h3>资产统计</h3>
              <pre class="json-view">{{ JSON.stringify(assetStats, null, 2) }}</pre>
            </article>
          </section>
        </template>
        <template v-else>
          <section class="grid">
            <article class="panel">
              <h3>字典管理</h3>
              <div class="toolbar report-filter">
                <input v-model="systemFilter.dictKeyword" placeholder="字典名称" />
                <select v-model="systemFilter.dictStatus">
                  <option value="">全部状态</option>
                  <option value="ACTIVE">启用</option>
                  <option value="DISABLED">停用</option>
                </select>
                <button class="ghost" @click="searchSystem">查询</button>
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
              <h3>字典项</h3>
              <form class="form compact" @submit.prevent="saveDictItem">
                <label>
                  <span>字典类型</span>
                  <select v-model="systemFilter.selectedDictTypeId" @change="handleDictTypeChange">
                    <option value="">请选择</option>
                    <option v-for="type in dictTypes" :key="type.id" :value="type.id">{{ type.dictName }}</option>
                  </select>
                </label>
                <label>
                  <span>标签</span>
                  <input v-model="dictItemForm.itemLabel" />
                </label>
                <label>
                  <span>值</span>
                  <input v-model="dictItemForm.itemValue" />
                </label>
                <label>
                  <span>排序</span>
                  <input v-model="dictItemForm.sortOrder" type="number" />
                </label>
                <button class="primary" :disabled="loading">保存字典项</button>
              </form>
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
              <form class="form compact inline-form" @submit.prevent="saveConfig">
                <input v-model="configForm.id" placeholder="配置ID" />
                <input v-model="configForm.configValue" placeholder="配置值" />
                <button class="primary" :disabled="loading">更新配置</button>
              </form>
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
                  <input v-model="systemFilter.startDate" type="date" />
                  <input v-model="systemFilter.endDate" type="date" />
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
                    <td>{{ log.operatedAt }}</td>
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
                    <td>{{ log.loginResult }}</td>
                    <td>{{ log.loggedAt }}</td>
                  </tr>
                </tbody>
              </table>
              <p class="muted">共 {{ loginLogTotal }} 条</p>
            </article>
          </section>
        </template>
      </section>
    </section>
  </main>
</template>
