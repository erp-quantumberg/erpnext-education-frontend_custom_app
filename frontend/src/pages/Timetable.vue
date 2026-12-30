<template>
  <div class="app-shell">
    <main class="main-content">
      <div class="content-container">
        <!-- HEADER -->
        <section class="page-header">
          <PortalMenuButton />
          <div class="header-copy">
            <div class="title-row">
              <div class="title-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="22" height="22" fill="none">
                  <rect x="3" y="5" width="18" height="16" rx="2.5" stroke="currentColor" stroke-width="1.7" />
                  <path d="M8 3v4M16 3v4M3 10h18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                  <path d="M8 14h3M13 14h3M8 17.5h3" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
                </svg>
              </div>
              <h1>Timetable</h1>
            </div>
            <p class="page-subtitle">Weekly class schedule, periods, instructors and room assignments.</p>
          </div>
        </section>

        <!-- ERROR -->
        <div v-if="error" class="error-box">
          <div class="error-icon">!</div>
          <div class="error-copy">
            <strong>Unable to load timetable</strong>
            <p>{{ error }}</p>
          </div>
          <button class="retry-button" @click="loadTimetable">Try Again</button>
        </div>

        <!-- LOADING -->
        <div v-else-if="loading && !records.length" class="loading-state">
          <div class="loader"></div>
          <p>Loading timetable...</p>
        </div>

        <template v-else>
          <!-- OVERVIEW STATS -->
          <section class="summary-grid">
            <article class="summary-card">
              <span class="summary-label">Total Sessions</span>
              <strong class="summary-value">{{ filteredRecords.length }}</strong>
              <span class="summary-hint">In current view</span>
            </article>
            <article class="summary-card">
              <span class="summary-label">Courses</span>
              <strong class="summary-value">{{ uniqueCourses }}</strong>
              <span class="summary-hint">Scheduled subjects</span>
            </article>
            <article class="summary-card">
              <span class="summary-label">Instructors</span>
              <strong class="summary-value">{{ uniqueInstructors }}</strong>
              <span class="summary-hint">Teaching faculty</span>
            </article>
            <article class="summary-card">
              <span class="summary-label">Scheduled</span>
              <strong class="summary-value">{{ activeSchedules }}</strong>
              <span class="summary-hint">Active classes</span>
            </article>
          </section>

          <!-- TODAY / NEXT UP SPOTLIGHT -->
          <section v-if="spotlight" class="spotlight-card">
            <div class="spotlight-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none">
                <circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="1.7" />
                <path d="M12 8v4l2.5 1.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
              </svg>
            </div>
            <div class="spotlight-main">
              <div class="spotlight-kicker">
                <span class="live-dot"></span>
                {{ spotlight.isToday ? 'TODAY’S NEXT CLASS' : 'UPCOMING CLASS' }}
              </div>
              <h2>{{ spotlight.course || 'Class Session' }}</h2>
              <p>
                {{ formatDateLong(spotlight.date) }} · {{ formatClock(spotlight.fromTime) }} – {{ formatClock(spotlight.toTime) }}
                <span v-if="spotlight.instructor"> · {{ spotlight.instructor }}</span>
              </p>
            </div>
            <div class="spotlight-meta">
              <div v-if="spotlight.room" class="spotlight-chip">⌖ {{ spotlight.room }}</div>
              <div v-if="spotlight.studentGroup" class="spotlight-chip">{{ spotlight.studentGroup }}</div>
            </div>
          </section>

          <!-- TOOLBAR -->
          <section class="toolbar-panel">
            <div class="toolbar-top">
              <div class="view-tabs" role="tablist" aria-label="Timetable view">
                <button
                  v-for="tab in viewTabs"
                  :key="tab.id"
                  type="button"
                  class="view-tab"
                  :class="{ active: viewMode === tab.id }"
                  @click="viewMode = tab.id"
                >
                  <span class="tab-icon" aria-hidden="true">{{ tab.icon }}</span>
                  {{ tab.label }}
                </button>
              </div>

              <div class="toolbar-tools">
                <label class="search-box">
                  <span class="search-icon" aria-hidden="true">⌕</span>
                  <input
                    v-model.trim="searchQuery"
                    type="text"
                    placeholder="Search course, instructor, room..."
                    aria-label="Search timetable"
                  />
                </label>

                <button
                  v-if="!isStudent"
                  type="button"
                  class="filter-toggle"
                  :class="{ active: showAdvancedFilters }"
                  @click="showAdvancedFilters = !showAdvancedFilters"
                >
                  Filters
                  <span v-if="hasActiveFilters" class="filter-dot"></span>
                </button>
              </div>
            </div>

            <div class="toolbar-bottom">
              <div class="date-nav">
                <button type="button" class="nav-arrow" :aria-label="viewMode === 'week' ? 'Previous week' : 'Previous day'" @click="shiftPeriod(-1)">‹</button>
                <button type="button" class="today-button" @click="jumpToToday">Today</button>
                <button type="button" class="nav-arrow" :aria-label="viewMode === 'week' ? 'Next week' : 'Next day'" @click="shiftPeriod(1)">›</button>
                <span class="period-label">{{ periodLabel }}</span>
              </div>

              <div v-if="viewMode === 'week'" class="day-chips">
                <button
                  v-for="day in weekDates"
                  :key="day.iso"
                  type="button"
                  class="day-chip"
                  :class="{ today: day.isToday, selected: selectedDay === day.iso }"
                  @click="openDay(day.iso)"
                >
                  <small>{{ day.shortName }}</small>
                  <strong>{{ day.dayNum }}</strong>
                  <i v-if="sessionsOn(day.iso).length" class="chip-dot"></i>
                </button>
              </div>
            </div>

            <!-- ADVANCED FILTERS (STAFF) -->
            <div v-if="showAdvancedFilters && !isStudent" class="advanced-filters">
              <div class="advanced-header">
                <strong>Refine schedules</strong>
                <button v-if="hasActiveFilters" type="button" class="clear-filter-btn" @click="clearFilters">
                  Clear all
                </button>
              </div>
              <div class="filter-grid">
                <label v-if="!isInstructor" class="filter-field">
                  <span>Branch</span>
                  <select v-model="branchFilter">
                    <option value="">All Branches</option>
                    <option v-for="option in masterOptions.branch" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label v-if="!isInstructor" class="filter-field">
                  <span>Division</span>
                  <select v-model="divisionFilter">
                    <option value="">All Divisions</option>
                    <option v-for="option in masterOptions.division" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label v-if="!isInstructor" class="filter-field">
                  <span>Standard</span>
                  <select v-model="standardFilter">
                    <option value="">All Standards</option>
                    <option v-for="option in masterOptions.standard" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label class="filter-field">
                  <span>Academic Year</span>
                  <select v-model="yearFilter">
                    <option value="">All Academic Years</option>
                    <option v-for="option in masterOptions.year" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label class="filter-field">
                  <span>Student Group</span>
                  <select v-model="groupFilter">
                    <option value="">All Student Groups</option>
                    <option v-for="option in masterOptions.group" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label class="filter-field">
                  <span>Course</span>
                  <select v-model="courseFilter">
                    <option value="">All Courses</option>
                    <option v-for="option in courseOptions" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label v-if="!isInstructor" class="filter-field">
                  <span>Instructor</span>
                  <select v-model="instructorFilter">
                    <option value="">All Instructors</option>
                    <option v-for="option in instructorOptions" :key="option.value" :value="option.value">
                      {{ option.label }}
                    </option>
                  </select>
                </label>

                <label class="filter-field">
                  <span>From Date</span>
                  <input v-model="fromDate" type="date" />
                </label>

                <label class="filter-field">
                  <span>To Date</span>
                  <input v-model="toDate" type="date" />
                </label>
              </div>
            </div>

            <!-- STATUS FILTER CHIPS -->
            <div v-if="statusOptions.length > 1" class="status-chips">
              <button
                type="button"
                class="status-chip"
                :class="{ active: !statusFilter }"
                @click="statusFilter = ''"
              >
                All statuses
              </button>
              <button
                v-for="status in statusOptions"
                :key="status"
                type="button"
                class="status-chip"
                :class="{ active: statusFilter === status }"
                @click="statusFilter = status"
              >
                <span class="status-dot" :class="statusClass(status)"></span>
                {{ status }}
              </button>
            </div>

            <div class="filter-footer">
              Showing <strong>{{ filteredRecords.length }}</strong> of
              <strong>{{ records.length }}</strong> sessions
            </div>
          </section>

          <!-- WEEKLY GRID VIEW -->
          <section v-if="viewMode === 'week'" class="timetable-panel">
            <div class="panel-heading">
              <div>
                <div class="eyebrow">WEEKLY OVERVIEW</div>
                <h2>Class Schedule</h2>
              </div>
              <span class="panel-count">{{ weekSessions.length }} sessions this week</span>
            </div>

            <div v-if="!gridRows.length" class="empty-state">
              <div class="empty-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="28" height="28" fill="none">
                  <rect x="3" y="5" width="18" height="16" rx="2.5" stroke="currentColor" stroke-width="1.6" />
                  <path d="M8 3v4M16 3v4M3 10h18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
              </div>
              <strong>No classes in this week</strong>
              <p>{{ records.length ? 'Try another week or clear the active filters.' : 'No timetable sessions are available yet.' }}</p>
              <button v-if="latestDate" type="button" class="empty-action" @click="jumpToDate(latestDate)">
                Go to latest schedule
              </button>
            </div>

            <div v-else-if="isNarrow" class="week-stacked">
              <div
                v-for="day in weekDates"
                :key="day.iso"
                class="stacked-day"
                :class="{ today: day.isToday }"
              >
                <div class="stacked-day-head">
                  <div class="stacked-day-title">
                    <span>{{ day.shortName }}</span>
                    <strong>{{ day.dayNum }}</strong>
                    <span v-if="day.isToday" class="today-tag">TODAY</span>
                  </div>
                  <span class="stacked-count">{{ sessionsOn(day.iso).length }} classes</span>
                </div>
                <div v-if="!sessionsOn(day.iso).length" class="stacked-empty">No classes scheduled</div>
                <div v-else class="stacked-list">
                  <button
                    v-for="session in sessionsOnSorted(day.iso)"
                    :key="session.id || session.course + session.fromTime"
                    type="button"
                    class="stacked-card"
                    :class="'tone-' + courseTone(session.course)"
                    @click="selectedSession = session"
                  >
                    <div class="stacked-time">
                      <strong>{{ formatClock(session.fromTime) }}</strong>
                      <span>{{ formatClock(session.toTime) }}</span>
                    </div>
                    <div class="stacked-info">
                      <strong>{{ session.course || 'Class Session' }}</strong>
                      <span v-if="session.instructor">{{ session.instructor }}</span>
                      <span v-if="session.room">⌖ {{ session.room }}</span>
                      <span v-if="session.studentGroup" class="session-group">{{ session.studentGroup }}</span>
                    </div>
                    <span class="status-dot" :class="statusClass(session.status)"></span>
                  </button>
                </div>
              </div>
            </div>

            <div v-else class="grid-scroll">
              <div class="timetable-grid">
                <div class="grid-corner">TIME</div>
                <div
                  v-for="day in weekDates"
                  :key="day.iso"
                  class="grid-day-head"
                  :class="{ today: day.isToday }"
                >
                  <span>{{ day.shortName }}</span>
                  <strong>{{ day.dayNum }}</strong>
                  <span v-if="day.isToday" class="today-tag">TODAY</span>
                </div>

                <template v-for="row in gridRows" :key="row.key">
                  <div class="grid-time">
                    <strong>{{ row.fromLabel }}</strong>
                    <span>{{ row.toLabel }}</span>
                  </div>
                  <div
                    v-for="day in weekDates"
                    :key="day.iso + '-' + row.key"
                    class="grid-cell"
                    :class="{ today: day.isToday }"
                  >
                    <button
                      v-for="session in row.cells[day.iso]"
                      :key="session.id || session.course + session.fromTime"
                      type="button"
                      class="session-card"
                      :class="'tone-' + courseTone(session.course)"
                      @click="selectedSession = session"
                    >
                      <span class="session-top">
                        <span class="status-dot" :class="statusClass(session.status)"></span>
                        <span class="session-course-code">{{ courseInitial(session.course) }}</span>
                        <span class="session-time">{{ formatClock(session.fromTime) }}</span>
                      </span>
                      <strong class="session-course">{{ session.course || 'Class Session' }}</strong>
                      <span v-if="session.instructor" class="session-detail">{{ session.instructor }}</span>
                      <span v-if="session.room" class="session-detail">⌖ {{ session.room }}</span>
                      <span v-if="session.studentGroup" class="session-group">{{ session.studentGroup }}</span>
                    </button>
                    <span v-if="!row.cells[day.iso].length" class="cell-empty" aria-hidden="true">—</span>
                  </div>
                </template>
              </div>
            </div>

            <div class="panel-legend">
              <span><i class="status-dot success"></i> Scheduled</span>
              <span><i class="status-dot warning"></i> Changed / Pending</span>
              <span><i class="status-dot danger"></i> Cancelled</span>
              <span class="legend-hint">Select any class for full details</span>
            </div>
          </section>

          <!-- DAY AGENDA VIEW -->
          <section v-else-if="viewMode === 'day'" class="timetable-panel">
            <div class="panel-heading">
              <div>
                <div class="eyebrow">DAY AGENDA</div>
                <h2>{{ formatDateLong(selectedDay) }}</h2>
              </div>
              <span class="panel-count">{{ selectedDaySessions.length }} sessions</span>
            </div>

            <div v-if="!selectedDaySessions.length" class="empty-state">
              <div class="empty-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="28" height="28" fill="none">
                  <circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="1.6" />
                  <path d="M12 8v4l2.5 1.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
              </div>
              <strong>No classes scheduled</strong>
              <p>There are no sessions for this day matching the current filters.</p>
            </div>

            <div v-else class="agenda-list">
              <button
                v-for="session in selectedDaySessions"
                :key="session.id || session.course + session.fromTime"
                type="button"
                class="agenda-item"
                @click="selectedSession = session"
              >
                <div class="agenda-time">
                  <strong>{{ formatClock(session.fromTime) }}</strong>
                  <span>{{ formatClock(session.toTime) }}</span>
                </div>
                <div class="agenda-rail"><span class="status-dot" :class="statusClass(session.status)"></span></div>
                <div class="agenda-card">
                  <div class="agenda-card-top">
                    <strong>{{ session.course || 'Class Session' }}</strong>
                    <span class="status-pill" :class="statusClass(session.status)">
                      {{ session.status || 'Scheduled' }}
                    </span>
                  </div>
                  <div class="agenda-card-meta">
                    <span v-if="session.instructor">👤 {{ session.instructor }}</span>
                    <span v-if="session.room">⌖ {{ session.room }}</span>
                    <span v-if="session.studentGroup">{{ session.studentGroup }}</span>
                  </div>
                </div>
              </button>
            </div>
          </section>

          <!-- LIST VIEW -->
          <section v-else class="timetable-panel">
            <div class="panel-heading">
              <div>
                <div class="eyebrow">DAY SESSIONS</div>
                <h2>{{ formatDateLong(selectedDay) }}</h2>
              </div>
              <span class="panel-count">{{ selectedDaySessions.length }} records</span>
            </div>

            <div v-if="!selectedDaySessions.length" class="empty-state">
              <div class="empty-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="28" height="28" fill="none">
                  <circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="1.6" />
                  <path d="M12 8v4l2.5 1.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
              </div>
              <strong>No timetable entries for this day</strong>
              <p>{{ records.length ? 'Try another day or clear the active filters.' : 'No timetable sessions are available yet.' }}</p>
            </div>

            <div v-else class="table-wrap record-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Course</th>
                    <th>Student Group</th>
                    <th>Instructor</th>
                    <th>Date</th>
                    <th>Time</th>
                    <th>Room</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="item in selectedDaySessions"
                    :key="item.id || item.course + item.date + item.fromTime"
                    class="clickable-row"
                    @click="selectedSession = item"
                  >
                    <td>
                      <div class="name-cell">
                        <span class="record-badge">{{ courseInitial(item.course) }}</span>
                        <div>
                          <strong>{{ item.course || '—' }}</strong>
                          <small>{{ item.id || 'Schedule' }}</small>
                        </div>
                      </div>
                    </td>
                    <td>{{ item.studentGroup || '—' }}</td>
                    <td>{{ item.instructor || '—' }}</td>
                    <td>{{ formatDate(item.date) }}</td>
                    <td>{{ formatTimeRange(item) }}</td>
                    <td>{{ item.room || '—' }}</td>
                    <td>
                      <span class="status-pill" :class="statusClass(item.status)">
                        {{ item.status || 'Scheduled' }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </template>
      </div>
    </main>

    <!-- SESSION DETAILS MODAL -->
    <div v-if="selectedSession" class="modal-backdrop" @click.self="selectedSession = null">
      <div class="session-modal" role="dialog" aria-modal="true" aria-label="Session details">
        <div class="modal-header">
          <div>
            <div class="eyebrow">SESSION DETAILS</div>
            <h2>{{ selectedSession.course || 'Class Session' }}</h2>
          </div>
          <button type="button" class="modal-close" aria-label="Close" @click="selectedSession = null">×</button>
        </div>

        <div class="modal-status">
          <span class="status-pill" :class="statusClass(selectedSession.status)">
            {{ selectedSession.status || 'Scheduled' }}
          </span>
        </div>

        <dl class="detail-grid">
          <div><dt>Date</dt><dd>{{ formatDateLong(selectedSession.date) }}</dd></div>
          <div><dt>Time</dt><dd>{{ formatTimeRange(selectedSession) }}</dd></div>
          <div><dt>Student Group</dt><dd>{{ selectedSession.studentGroup || '—' }}</dd></div>
          <div><dt>Instructor</dt><dd>{{ selectedSession.instructor || '—' }}</dd></div>
          <div><dt>Room</dt><dd>{{ selectedSession.room || '—' }}</dd></div>
          <div><dt>Academic Year</dt><dd>{{ selectedSession.academicYear || '—' }}</dd></div>
          <div v-if="selectedSession.program"><dt>Program</dt><dd>{{ selectedSession.program }}</dd></div>
          <div v-if="selectedSession.id"><dt>Reference</dt><dd>{{ selectedSession.id }}</dd></div>
        </dl>

        <div class="modal-footer">
          <button type="button" class="modal-done" @click="selectedSession = null">Done</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { getContext, isInstructorUser, isStudentUser } from '@/lib/context'
import PortalMenuButton from '@/components/PortalMenuButton.vue'

const loading = ref(true)
const error = ref('')
const records = ref([])
const context = ref(null)
const mode = ref('admin')

const searchQuery = ref('')
const statusFilter = ref('')

const viewMode = ref('day')
const showAdvancedFilters = ref(false)
const selectedSession = ref(null)
const calendarInitialized = ref(false)
const weekStart = ref(startOfWeek(new Date()))
const selectedDay = ref(toISO(new Date()))
const isNarrow = ref(typeof window !== 'undefined' && window.innerWidth <= 1100)

const viewTabs = [
  { id: 'week', label: 'Week', icon: '▦' },
  { id: 'day', label: 'Day', icon: '☰' },
  { id: 'list', label: 'List', icon: '≣' },
]

const isStudent = computed(() => isStudentUser(context.value) || mode.value === 'student')
const isInstructor = computed(
  () => isInstructorUser(context.value) || mode.value === 'instructor'
)

const branchFilter = ref('')
const divisionFilter = ref('')
const standardFilter = ref('')
const yearFilter = ref('')
const groupFilter = ref('')
const courseFilter = ref('')
const instructorFilter = ref('')
const fromDate = ref('')
const toDate = ref('')

const masterOptions = ref({
  branch: [],
  division: [],
  standard: [],
  year: [],
  group: [],
  course: [],
  instructor: [],
})

const courseOptions = computed(() => masterOptions.value.course)
const instructorOptions = computed(() => masterOptions.value.instructor)

const statusOptions = computed(() => {
  return [...new Set(
    records.value
      .map((item) => String(item.status || 'Scheduled').trim())
      .filter(Boolean)
  )].sort((a, b) => a.localeCompare(b))
})

const filteredRecords = computed(() => {
  const query = searchQuery.value.toLowerCase().trim()

  return records.value.filter((item) => {
    const searchable = [
      item.course,
      item.studentGroup,
      item.instructor,
      item.room,
      item.id,
      item.status,
      item.date,
    ].map((value) => String(value || '').toLowerCase()).join(' ')

    const matchesSearch = !query || searchable.includes(query)
    const itemStatus = String(item.status || 'Scheduled').trim()
    const matchesStatus = !statusFilter.value || itemStatus === statusFilter.value

    return matchesSearch && matchesStatus
  })
})

const hasActiveFilters = computed(() => {
  return Boolean(
    searchQuery.value ||
    statusFilter.value ||
    branchFilter.value ||
    divisionFilter.value ||
    standardFilter.value ||
    yearFilter.value ||
    groupFilter.value ||
    courseFilter.value ||
    instructorFilter.value ||
    fromDate.value ||
    toDate.value
  )
})

const uniqueCourses = computed(() => {
  return new Set(filteredRecords.value.map((item) => String(item.course || '').trim()).filter(Boolean)).size
})

const uniqueInstructors = computed(() => {
  return new Set(filteredRecords.value.map((item) => String(item.instructor || '').trim()).filter(Boolean)).size
})

const activeSchedules = computed(() => {
  return filteredRecords.value.filter((item) => {
    const status = String(item.status || '').trim().toLowerCase()
    return !status || status === 'scheduled' || status === 'active'
  }).length
})

const todayISO = computed(() => toISO(new Date()))

const latestDate = computed(() => {
  const dates = filteredRecords.value
    .map((item) => dateKey(item.date))
    .filter(Boolean)
    .sort()
  return dates.length ? dates[dates.length - 1] : ''
})

const weekDates = computed(() => {
  return Array.from({ length: 7 }, (_, index) => {
    const date = addDays(weekStart.value, index)
    const iso = toISO(date)
    return {
      iso,
      date,
      shortName: new Intl.DateTimeFormat('en-IN', { weekday: 'short' }).format(date),
      dayNum: date.getDate(),
      isToday: iso === todayISO.value,
    }
  })
})

const weekSessions = computed(() => {
  const keys = new Set(weekDates.value.map((day) => day.iso))
  return filteredRecords.value.filter((item) => keys.has(dateKey(item.date)))
})

const gridRows = computed(() => {
  if (!weekSessions.value.length) return []

  const slotMap = new Map()
  weekSessions.value.forEach((item) => {
    const from = normalizeTime(item.fromTime)
    const to = normalizeTime(item.toTime)
    const key = `${from}|${to}`
    if (!slotMap.has(key)) {
      slotMap.set(key, { key, from, to, cells: {} })
    }
    const row = slotMap.get(key)
    const day = dateKey(item.date)
    if (!row.cells[day]) row.cells[day] = []
    row.cells[day].push(item)
  })

  const days = weekDates.value.map((day) => day.iso)
  return [...slotMap.values()]
    .sort((a, b) => a.from.localeCompare(b.from))
    .slice(0, 14)
    .map((row) => {
      days.forEach((day) => {
        if (!row.cells[day]) row.cells[day] = []
        row.cells[day].sort((a, b) => String(a.course || '').localeCompare(String(b.course || '')))
      })
      return {
        ...row,
        fromLabel: formatClock(row.from),
        toLabel: formatClock(row.to),
      }
    })
})

const periodLabel = computed(() => {
  if (viewMode.value === 'day') {
    return formatDateLong(selectedDay.value)
  }
  const first = weekDates.value[0].date
  const last = weekDates.value[6].date
  const firstText = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short' }).format(first)
  const lastText = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }).format(last)
  return `${firstText} – ${lastText}`
})

function sessionsOn(iso) {
  return filteredRecords.value.filter((item) => dateKey(item.date) === iso)
}

function sessionsOnSorted(iso) {
  return sessionsOn(iso).slice().sort((a, b) =>
    normalizeTime(a.fromTime).localeCompare(normalizeTime(b.fromTime))
  )
}

const selectedDaySessions = computed(() => sessionsOnSorted(selectedDay.value))

const spotlight = computed(() => {
  if (!filteredRecords.value.length) return null
  const today = todayISO.value
  const upcoming = filteredRecords.value
    .filter((item) => dateKey(item.date) >= today)
    .slice()
    .sort((a, b) =>
      (dateKey(a.date) + normalizeTime(a.fromTime)).localeCompare(
        dateKey(b.date) + normalizeTime(b.fromTime)
      )
    )
  const item = upcoming[0] || filteredRecords.value.slice().sort((a, b) =>
    (dateKey(b.date) + normalizeTime(b.fromTime)).localeCompare(
      dateKey(a.date) + normalizeTime(a.fromTime)
    )
  )[0]
  if (!item) return null
  return {
    ...item,
    isToday: dateKey(item.date) === today,
  }
})

// ---------- Date & time helpers ----------

function toISO(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function parseISO(value) {
  const key = dateKey(value)
  if (!key) return null
  const [year, month, day] = key.split('-').map(Number)
  return new Date(year, month - 1, day)
}

function dateKey(value) {
  if (!value) return ''
  const text = String(value)
  const match = text.match(/^(\d{4}-\d{2}-\d{2})/)
  return match ? match[1] : ''
}

function startOfWeek(date) {
  const result = new Date(date.getFullYear(), date.getMonth(), date.getDate())
  const weekday = (result.getDay() + 6) % 7 // Monday = 0
  result.setDate(result.getDate() - weekday)
  return result
}

function addDays(date, amount) {
  const result = new Date(date.getFullYear(), date.getMonth(), date.getDate())
  result.setDate(result.getDate() + amount)
  return result
}

function normalizeTime(value) {
  if (!value) return '00:00'
  const match = String(value).match(/^(\d{1,2}):(\d{2})/)
  if (!match) return '00:00'
  return `${match[1].padStart(2, '0')}:${match[2]}`
}

function formatClock(value) {
  if (!value) return '—'
  const normalized = normalizeTime(value)
  const [hourText, minute] = normalized.split(':')
  const hour = Number(hourText)
  const suffix = hour >= 12 ? 'PM' : 'AM'
  const displayHour = hour % 12 || 12
  return `${displayHour}:${minute} ${suffix}`
}

function formatDate(value) {
  const date = parseISO(value)
  if (!date) return value || '—'
  return new Intl.DateTimeFormat('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }).format(date)
}

function formatDateLong(value) {
  const date = parseISO(value)
  if (!date) return value || '—'
  return new Intl.DateTimeFormat('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(date)
}

function formatTimeRange(item) {
  if (!item.fromTime && !item.toTime) return '—'
  return `${formatClock(item.fromTime)} – ${formatClock(item.toTime)}`
}

function statusClass(status) {
  const normalized = String(status || '').trim().toLowerCase()
  if (!normalized) return 'neutral'
  if (['scheduled', 'active', 'confirmed'].includes(normalized)) return 'success'
  if (['cancelled', 'reassigned'].includes(normalized)) return 'danger'
  return 'warning'
}

function courseInitial(course) {
  const text = String(course || 'C').trim()
  return text ? text.charAt(0).toUpperCase() : 'C'
}

function courseTone(course) {
  const text = String(course || '')
  let hash = 0
  for (let index = 0; index < text.length; index += 1) {
    hash = (hash * 31 + text.charCodeAt(index)) % 6
  }
  return hash
}

// ---------- Calendar navigation ----------

function syncCalendar() {
  if (calendarInitialized.value) return
  jumpToToday()
  calendarInitialized.value = true
}

function shiftPeriod(direction) {
  if (viewMode.value === 'week') {
    weekStart.value = addDays(weekStart.value, direction * 7)
    const inWeek = weekDates.value.find((day) => day.isToday)
    const withSessions = weekDates.value.find((day) => sessionsOn(day.iso).length)
    selectedDay.value = inWeek
      ? inWeek.iso
      : (withSessions ? withSessions.iso : weekDates.value[0].iso)
  } else {
    const next = addDays(parseISO(selectedDay.value) || new Date(), direction)
    selectedDay.value = toISO(next)
    if (!weekDates.value.some((day) => day.iso === selectedDay.value)) {
      weekStart.value = startOfWeek(next)
    }
  }
}

function jumpToDate(iso) {
  const date = parseISO(iso)
  if (!date) return
  weekStart.value = startOfWeek(date)
  selectedDay.value = dateKey(iso)
}

function openDay(iso) {
  selectedDay.value = iso
  viewMode.value = 'day'
}

function jumpToToday() {
  jumpToDate(todayISO.value)
}

function handleKeydown(event) {
  if (event.key === 'Escape') selectedSession.value = null
}

function handleResize() {
  isNarrow.value = window.innerWidth <= 1100
}

// ---------- Data loading ----------

async function fetchJson(url) {
  const response = await fetch(url, {
    credentials: 'include',
    headers: { Accept: 'application/json' },
  })
  let result = null
  try {
    result = await response.json()
  } catch (jsonError) {
    throw new Error(`Invalid response received from ${url}`)
  }
  if (!response.ok) {
    throw new Error(result?.exception || result?.message || `Request failed with status ${response.status}`)
  }
  return result
}

async function fetchJsonPost(url, payload = {}) {
  const response = await fetch(url, {
    method: 'POST',
    credentials: 'include',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
  let result = null
  try {
    result = await response.json()
  } catch (jsonError) {
    throw new Error(`Invalid response received from ${url}`)
  }
  if (!response.ok) {
    throw new Error(result?.exception || result?.message || `Request failed with status ${response.status}`)
  }
  return result
}

function normalizeList(payload, key) {
  if (Array.isArray(payload)) return payload
  if (payload && typeof payload === 'object') {
    const value = payload[key]
    return Array.isArray(value) ? value : []
  }
  return []
}

function filterPayload() {
  const payload = {}
  const map = [
    ['academic_year', yearFilter.value],
    ['branch', branchFilter.value],
    ['division', divisionFilter.value],
    ['standard', standardFilter.value],
    ['group', groupFilter.value],
    ['course', courseFilter.value],
    ['instructor', instructorFilter.value],
    ['from_date', fromDate.value],
    ['to_date', toDate.value],
  ]
  map.forEach(([key, value]) => {
    if (value) payload[key] = value
  })
  return payload
}

function clearFilters() {
  searchQuery.value = ''
  statusFilter.value = ''
  branchFilter.value = ''
  divisionFilter.value = ''
  standardFilter.value = ''
  yearFilter.value = ''
  groupFilter.value = ''
  courseFilter.value = ''
  instructorFilter.value = ''
  fromDate.value = ''
  toDate.value = ''
}

async function loadTimetable() {
  loading.value = true
  error.value = ''
  try {
    let result
    const payload = isStudent.value ? {} : filterPayload()

    if (Object.keys(payload).length) {
      result = await fetchJsonPost(
        '/api/method/frontend_custom_app.api.education.get_course_schedules',
        { payload }
      )
    } else {
      result = await fetchJson('/api/method/frontend_custom_app.api.education.get_course_schedules')
    }

    const message = result?.message ?? result ?? {}
    mode.value =
      message.mode === 'student' || message.mode === 'instructor'
        ? message.mode
        : mode.value
    records.value = normalizeList(message, 'schedules')
    syncCalendar()
  } catch (err) {
    console.error('Timetable API error:', err)
    error.value = err?.message || 'Unable to load timetable data.'
  } finally {
    loading.value = false
  }
}

async function loadContext() {
  try {
    context.value = await getContext()
    if (!isStudent.value) {
      await loadMasterOptions()
    }
  } catch (err) {
    console.warn('Context API error:', err)
  }
}

async function fetchMasterNames(doctype, labelField) {
  const fields = encodeURIComponent(
    JSON.stringify(labelField ? ['name', labelField] : ['name'])
  )
  const response = await fetch(
    `/api/resource/${encodeURIComponent(doctype)}?fields=${fields}&limit_page_length=200&order_by=name%20asc`,
    { credentials: 'include', headers: { Accept: 'application/json' } }
  )
  if (!response.ok) return []
  const body = await response.json().catch(() => ({}))
  if (!Array.isArray(body.data)) return []
  return body.data.map((row) => ({
    value: row.name,
    label: labelField ? (row[labelField] || row.name) : row.name,
  }))
}

async function loadMasterOptions() {
  const [branch, division, standard, year, group, course, instructor] =
    await Promise.all([
      fetchMasterNames('Branch').catch(() => []),
      fetchMasterNames('Division').catch(() => []),
      fetchMasterNames('Standard').catch(() => []),
      fetchMasterNames('Academic Year').catch(() => []),
      fetchMasterNames('Student Group').catch(() => []),
      fetchMasterNames('Course', 'course_name').catch(() => []),
      fetchMasterNames('Instructor', 'instructor_name').catch(() => []),
    ])
  masterOptions.value = { branch, division, standard, year, group, course, instructor }
}

let filterTimer = null
watch(
  [branchFilter, divisionFilter, standardFilter, yearFilter, groupFilter, courseFilter, instructorFilter, fromDate, toDate],
  () => {
    if (isStudent.value) return
    if (filterTimer) clearTimeout(filterTimer)
    filterTimer = setTimeout(() => { loadTimetable() }, 250)
  }
)

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
  window.addEventListener('resize', handleResize)
  loadContext()
  loadTimetable()
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
  window.removeEventListener('resize', handleResize)
  if (filterTimer) clearTimeout(filterTimer)
})
</script>

<style scoped>
:global(body) {
  margin: 0;
  font-family: Inter, 'Segoe UI', sans-serif;
  background: var(--qb-canvas, #f7f9fc);
  color: var(--qb-text, #321247);
}

* {
  box-sizing: border-box;
}

.app-shell {
  display: flex;
  min-height: 100vh;
  background: var(--qb-canvas, #f7f9fc);
}

.main-content {
  flex: 1;
  min-width: 0;
  margin-left: 255px;
  min-height: 100vh;
  overflow-y: auto;
  overflow-x: hidden;
}

.content-container {
  padding: 28px 28px 44px;
  max-width: 1600px;
  margin: 0 auto;
}

/* Header */
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
  flex-wrap: wrap;
  gap: 12px 14px;
  margin-bottom: 22px;
}
.header-copy { flex: 1 1 180px; min-width: 0; }
.page-header > :deep(.portal-menu-button) { flex: 0 0 auto; }
@media (max-width: 1023px) {
  .page-header {
    display: grid !important;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: start;
    gap: 10px 12px;
  }
  .page-header > :deep(.portal-menu-button) {
    grid-column: 1;
    grid-row: 1;
    margin-top: 2px;
  }
  .page-header > .header-copy {
    grid-column: 2;
    grid-row: 1;
    min-width: 0;
  }
}

.title-row {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.title-icon {
  width: 46px;
  height: 46px;
  flex: 0 0 46px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
}

.page-header h1 {
  margin: 0;
  font-size: clamp(24px, 2vw, 30px);
  font-weight: 800;
  letter-spacing: -0.02em;
  color: var(--qb-text-strong, #251032);
}

.page-header p,
.page-subtitle {
  margin: 8px 0 0;
  font-size: 13px;
  color: var(--qb-muted, #75657d);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-actions :deep(.portal-menu-button) {
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 12px;
  background: var(--qb-surface, #fff);
  color: var(--qb-primary-text, #453d89);
  box-shadow: 0 4px 12px rgba(69, 61, 137, 0.08);
}

/* Error / loading */
.error-box {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: var(--qb-surface, #fff);
  border: 1px solid #fecdd3;
  border-radius: 16px;
  color: #9f1239;
  margin-bottom: 20px;
  box-shadow: 0 6px 20px rgba(69, 61, 137, 0.035);
}

.error-icon {
  width: 36px;
  height: 36px;
  flex: 0 0 36px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #ffe4e6;
  font-weight: 800;
}

.error-copy { flex: 1; }
.error-copy strong { display: block; margin-bottom: 4px; }
.error-copy p { margin: 0; font-size: 13px; }

.retry-button {
  border: 1px solid #fecdd3;
  border-radius: 10px;
  padding: 9px 14px;
  background: #fff1f2;
  color: #9f1239;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.loading-state {
  display: grid;
  place-items: center;
  min-height: 280px;
  background: var(--qb-surface, #fff);
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 16px;
  box-shadow: 0 6px 20px rgba(69, 61, 137, 0.035);
  color: var(--qb-muted, #75657d);
  font-size: 13px;
}

.loader {
  width: 38px;
  height: 38px;
  border: 3px solid var(--qb-border-light, #f0eaf4);
  border-top-color: var(--qb-primary, #453d89);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 10px;
}

/* Shared dashboard card */
.summary-card,
.spotlight-card,
.toolbar-panel,
.timetable-panel {
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 16px;
  background: var(--qb-surface, #fff);
  box-shadow: 0 6px 20px rgba(69, 61, 137, 0.035);
}

/* Summary */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 16px;
}

.summary-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 18px 20px;
}

.summary-label {
  color: var(--qb-muted, #75657d);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.summary-value {
  font-size: 27px;
  font-weight: 800;
  line-height: 1.1;
  color: var(--qb-text-strong, #251032);
  letter-spacing: -0.03em;
}

.summary-hint {
  color: var(--qb-muted, #75657d);
  font-size: 12px;
}

/* Spotlight */
.spotlight-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  margin-bottom: 16px;
}

.spotlight-icon {
  width: 42px;
  height: 42px;
  flex: 0 0 42px;
  display: grid;
  place-items: center;
  border-radius: 11px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
}

.spotlight-main { min-width: 0; flex: 1 1 320px; }

.spotlight-kicker {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.1em;
  color: var(--qb-primary-text, #453d89);
}

.live-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #22c55e;
}

.spotlight-main h2 {
  margin: 5px 0 3px;
  font-size: 18px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.spotlight-main p {
  margin: 0;
  font-size: 13px;
  color: var(--qb-muted, #75657d);
}

.spotlight-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
}

.spotlight-chip {
  padding: 7px 11px;
  border-radius: 9px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-text, #321247);
  font-size: 12px;
  font-weight: 700;
}

/* Toolbar */
.toolbar-panel {
  padding: 15px 18px;
  margin-bottom: 16px;
}

.toolbar-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.view-tabs {
  display: inline-flex;
  gap: 4px;
  padding: 4px;
  border-radius: 11px;
  background: var(--qb-surface-soft, #f8f5fa);
}

.view-tab {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 14px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  color: var(--qb-muted, #75657d);
  font: inherit;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
}

.view-tab.active {
  border-color: var(--qb-border, #e7ddf0);
  background: var(--qb-surface, #fff);
  color: var(--qb-primary-text, #453d89);
  box-shadow: 0 2px 8px rgba(69, 61, 137, 0.08);
}

.tab-icon { font-size: 14px; line-height: 1; }

.toolbar-tools {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 12px;
  font-size: 18px;
  color: var(--qb-muted, #75657d);
  pointer-events: none;
}

.search-box input {
  width: 260px;
  height: 38px;
  padding: 0 12px 0 34px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  font: inherit;
  font-size: 13px;
  outline: none;
}

.search-box input:focus {
  border-color: var(--qb-primary, #453d89);
  box-shadow: 0 0 0 3px rgba(69, 61, 137, 0.12);
}

.filter-toggle {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 38px;
  padding: 0 14px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  font: inherit;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.filter-toggle.active,
.filter-toggle:hover {
  border-color: var(--qb-primary, #453d89);
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
}

.filter-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--qb-magenta, #b83c91);
}

.toolbar-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--qb-border-light, #f0eaf4);
}

.date-nav {
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-arrow,
.today-button {
  height: 34px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 9px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.nav-arrow { width: 34px; font-size: 19px; line-height: 1; }
.today-button { padding: 0 13px; font-size: 12px; color: var(--qb-primary-text, #453d89); }
.nav-arrow:hover,
.today-button:hover { background: var(--qb-surface-soft, #f8f5fa); border-color: #c9c4e4; }

.period-label {
  margin-left: 8px;
  font-size: 13px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.day-chips {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.day-chip {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 46px;
  padding: 6px 8px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  cursor: pointer;
  transition: all 0.15s ease;
}

.day-chip small {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.day-chip strong { font-size: 15px; font-weight: 800; line-height: 1.2; }

.day-chip.today {
  border-color: var(--qb-primary, #453d89);
  background: var(--qb-surface-soft, #f8f5fa);
}

.day-chip.today small { color: var(--qb-primary-text, #453d89); }

.day-chip.selected:not(.today) {
  border-color: var(--qb-primary, #453d89);
  box-shadow: 0 0 0 2px rgba(69, 61, 137, 0.12);
}

.chip-dot {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--qb-magenta, #b83c91);
}

/* Advanced filters */
.advanced-filters {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--qb-border-light, #f0eaf4);
}

.advanced-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.advanced-header strong {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.clear-filter-btn {
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 9px;
  padding: 6px 11px;
  background: var(--qb-surface, #fff);
  color: var(--qb-primary-text, #453d89);
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.clear-filter-btn:hover { background: var(--qb-surface-soft, #f8f5fa); }

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(165px, 1fr));
  gap: 12px;
}

.filter-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.filter-field > span {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.filter-field input,
.filter-field select {
  width: 100%;
  height: 38px;
  padding: 0 11px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 9px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  font: inherit;
  font-size: 13px;
  outline: none;
}

.filter-field input:focus,
.filter-field select:focus { border-color: var(--qb-primary, #453d89); }

.status-chips {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 14px;
}

.status-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 11px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 999px;
  background: var(--qb-surface, #fff);
  color: var(--qb-muted, #75657d);
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  text-transform: capitalize;
  cursor: pointer;
}

.status-chip.active {
  border-color: var(--qb-primary, #453d89);
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
}

.filter-footer {
  margin-top: 12px;
  padding-top: 11px;
  border-top: 1px solid var(--qb-border-light, #f0eaf4);
  color: var(--qb-muted, #75657d);
  font-size: 12px;
}

.filter-footer strong { color: var(--qb-text-strong, #251032); }

/* Panels */
.timetable-panel {
  padding: 18px 20px;
}

.panel-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 15px;
}

.eyebrow {
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.12em;
  color: var(--qb-muted, #75657d);
}

.panel-heading h2 {
  margin: 4px 0 0;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: -0.015em;
  color: var(--qb-text-strong, #251032);
}

.panel-count {
  padding: 6px 11px;
  border-radius: 999px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  font-size: 12px;
  font-weight: 700;
}

/* Weekly grid — fits within the page width */
.grid-scroll {
  width: 100%;
  overflow: visible;
  border: 1px solid var(--qb-border-light, #f0eaf4);
  border-radius: 12px;
}

.timetable-grid {
  display: grid;
  grid-template-columns: 70px repeat(7, minmax(0, 1fr));
  width: 100%;
}

.grid-corner,
.grid-day-head {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 10px 8px;
  border-bottom: 1px solid var(--qb-border, #e7ddf0);
  background: var(--qb-surface-soft, #f8f5fa);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.grid-day-head {
  border-left: 1px solid var(--qb-border-light, #f0eaf4);
  justify-content: center;
}

.grid-day-head span { font-size: 11px; }
.grid-day-head strong { font-size: 14px; color: var(--qb-text-strong, #251032); }

.grid-day-head.today {
  background: var(--qb-surface-soft, #f3eff9);
  color: var(--qb-primary-text, #453d89);
}

.grid-day-head.today strong { color: var(--qb-primary-text, #453d89); }

.today-tag {
  padding: 2px 5px;
  border-radius: 5px;
  background: var(--qb-surface, #fff);
  color: var(--qb-primary-text, #453d89);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.05em;
}

.grid-time {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 2px;
  padding: 8px 7px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  background: var(--qb-surface-soft, #fcfbfd);
}

.grid-time strong {
  font-size: 11px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
  white-space: nowrap;
}

.grid-time span {
  font-size: 10px;
  color: var(--qb-muted, #75657d);
  white-space: nowrap;
}

.grid-cell {
  display: flex;
  flex-direction: column;
  gap: 7px;
  min-height: 118px;
  padding: 8px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  border-left: 1px solid var(--qb-border-light, #f0eaf4);
  background: var(--qb-surface, #fff);
}

.grid-cell.today { background: #fcfafd; }

.cell-empty {
  margin: auto;
  color: var(--qb-border, #e7ddf0);
  font-size: 15px;
}

.session-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  width: 100%;
  min-width: 0;
  padding: 8px 9px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-left: 3px solid var(--qb-primary, #453d89);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  text-align: left;
  font: inherit;
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

.session-card:hover {
  transform: translateY(-1px);
  border-color: #c9c4e4;
  box-shadow: 0 6px 16px rgba(69, 61, 137, 0.12);
}

.session-card.tone-0 { border-left-color: #0369a1; }
.session-card.tone-1 { border-left-color: #15803d; }
.session-card.tone-2 { border-left-color: #c2410c; }
.session-card.tone-3 { border-left-color: var(--qb-brand-violet, #6d28d9); }
.session-card.tone-4 { border-left-color: #4338ca; }
.session-card.tone-5 { border-left-color: #0f766e; }

.session-top {
  display: flex;
  align-items: center;
  gap: 5px;
  width: 100%;
}

.session-course-code {
  display: grid;
  place-items: center;
  width: 18px;
  height: 18px;
  flex: 0 0 18px;
  border-radius: 6px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  font-size: 10px;
  font-weight: 800;
}

.session-time {
  margin-left: auto;
  font-size: 9px;
  font-weight: 700;
  color: var(--qb-muted, #75657d);
  white-space: nowrap;
}

.session-course {
  font-size: 12px;
  font-weight: 800;
  line-height: 1.3;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.session-detail {
  font-size: 10px;
  color: var(--qb-muted, #75657d);
  overflow-wrap: anywhere;
}

.session-group {
  margin-top: 2px;
  padding: 2px 6px;
  border-radius: 6px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  font-size: 9px;
  font-weight: 700;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.panel-legend {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  margin-top: 13px;
  font-size: 12px;
  color: var(--qb-muted, #75657d);
}

.panel-legend > span {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.legend-hint { margin-left: auto; color: var(--qb-muted, #75657d); font-style: italic; }

/* Status dots & pills */
.status-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  border-radius: 50%;
  background: #94a3b8;
}

.status-dot.success { background: #22c55e; }
.status-dot.warning { background: #f59e0b; }
.status-dot.danger { background: #ef4444; }
.status-dot.neutral { background: #94a3b8; }

.status-pill {
  display: inline-flex;
  align-items: center;
  padding: 5px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  text-transform: capitalize;
  white-space: nowrap;
}

.status-pill.success { background: #dcfce7; color: #15803d; }
.status-pill.warning { background: #ffedd5; color: #c2410c; }
.status-pill.danger { background: #fee2e2; color: #b91c1c; }
.status-pill.neutral { background: var(--qb-surface-soft, #f8f5fa); color: var(--qb-muted, #75657d); }

/* Stacked week view (tablet / mobile) */
.week-stacked {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stacked-day {
  border: 1px solid var(--qb-border-light, #f0eaf4);
  border-radius: 12px;
  background: var(--qb-surface, #fff);
  overflow: hidden;
}

.stacked-day.today { border-color: var(--qb-primary, #453d89); }

.stacked-day-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 14px;
  background: var(--qb-surface-soft, #f8f5fa);
}

.stacked-day.today .stacked-day-head { background: #f3eff9; }

.stacked-day-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.stacked-day-title span {
  font-size: 12px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--qb-muted, #75657d);
}

.stacked-day-title strong {
  font-size: 17px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.stacked-count {
  font-size: 11px;
  font-weight: 700;
  color: var(--qb-primary-text, #453d89);
}

.stacked-empty {
  padding: 14px;
  font-size: 12px;
  color: var(--qb-muted, #75657d);
}

.stacked-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
}

.stacked-card {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-left: 3px solid var(--qb-primary, #453d89);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #321247);
  text-align: left;
  font: inherit;
  cursor: pointer;
}

.stacked-card.tone-0 { border-left-color: #0369a1; }
.stacked-card.tone-1 { border-left-color: #15803d; }
.stacked-card.tone-2 { border-left-color: #c2410c; }
.stacked-card.tone-3 { border-left-color: var(--qb-brand-violet, #6d28d9); }
.stacked-card.tone-4 { border-left-color: #4338ca; }
.stacked-card.tone-5 { border-left-color: #0f766e; }

.stacked-card:hover { box-shadow: 0 6px 16px rgba(69, 61, 137, 0.1); }

.stacked-time {
  display: flex;
  flex-direction: column;
  min-width: 76px;
  padding-top: 1px;
}

.stacked-time strong {
  font-size: 12px;
  font-weight: 800;
  color: var(--qb-primary-text, #453d89);
}

.stacked-time span {
  font-size: 10px;
  color: var(--qb-muted, #75657d);
}

.stacked-info {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 3px;
  flex: 1;
  min-width: 0;
}

.stacked-info > strong {
  font-size: 13px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.stacked-info > span:not(.session-group) {
  font-size: 11px;
  color: var(--qb-muted, #75657d);
  overflow-wrap: anywhere;
}

.stacked-card > .status-dot { margin-top: 5px; }

/* Day agenda */
.agenda-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.agenda-item {
  display: flex;
  align-items: stretch;
  gap: 14px;
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  text-align: left;
  font: inherit;
  cursor: pointer;
}

.agenda-time {
  display: flex;
  flex-direction: column;
  justify-content: center;
  width: 104px;
  flex: 0 0 104px;
}

.agenda-time strong {
  font-size: 13px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.agenda-time span { font-size: 11px; color: var(--qb-muted, #75657d); }

.agenda-rail {
  display: flex;
  justify-content: center;
  width: 20px;
  flex: 0 0 20px;
  padding-top: 20px;
  position: relative;
}

.agenda-rail::before {
  content: '';
  position: absolute;
  top: 26px;
  bottom: -12px;
  width: 1px;
  background: var(--qb-border, #e7ddf0);
}

.agenda-item:last-child .agenda-rail::before { display: none; }
.agenda-rail .status-dot { position: relative; z-index: 1; width: 10px; height: 10px; flex-basis: 10px; }

.agenda-card {
  flex: 1;
  min-width: 0;
  padding: 14px 16px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-left: 3px solid var(--qb-primary, #453d89);
  border-radius: 12px;
  background: var(--qb-surface, #fff);
  transition: box-shadow 0.15s ease, border-color 0.15s ease;
}

.agenda-item:hover .agenda-card {
  border-color: #c9c4e4;
  box-shadow: 0 6px 16px rgba(69, 61, 137, 0.1);
}

.agenda-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}

.agenda-card-top strong {
  font-size: 15px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.agenda-card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 8px;
  font-size: 12px;
  color: var(--qb-muted, #75657d);
}

/* List view */
.table-wrap { overflow-x: auto; }

.record-scroll {
  max-height: 520px;
  overflow-y: auto;
  scrollbar-width: thin;
}

.record-scroll thead th {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--qb-surface, #fff);
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 820px;
}

th, td {
  text-align: left;
  padding: 14px 12px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  vertical-align: middle;
}

th {
  color: var(--qb-muted, #75657d);
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

td { font-size: 13px; color: var(--qb-text, #321247); }

.clickable-row { cursor: pointer; }
.clickable-row:hover { background: var(--qb-surface-soft, #f8f5fa); }

.name-cell { display: flex; align-items: center; gap: 10px; }
.record-badge {
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  font-weight: 800;
}

.name-cell strong,
.name-cell small { display: block; }
.name-cell strong { color: var(--qb-text-strong, #251032); }
.name-cell small { color: var(--qb-muted, #75657d); margin-top: 2px; font-size: 11px; }

.empty-state {
  display: grid;
  place-items: center;
  text-align: center;
  min-height: 210px;
  padding: 30px 16px;
  color: var(--qb-muted, #75657d);
}

.empty-icon {
  width: 60px;
  height: 60px;
  display: grid;
  place-items: center;
  border-radius: 16px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  margin-bottom: 12px;
}

.empty-state strong { display: block; margin-bottom: 6px; font-size: 17px; color: var(--qb-text-strong, #251032); }
.empty-state p { margin: 0; font-size: 13px; color: var(--qb-muted, #75657d); }

.empty-action {
  margin-top: 16px;
  padding: 9px 15px;
  border: 0;
  border-radius: 9px;
  background: var(--qb-primary, #453d89);
  color: #fff;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

/* Modal */
.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: grid;
  place-items: center;
  padding: 18px;
  background: rgba(37, 16, 50, 0.35);
}

.session-modal {
  width: min(520px, 100%);
  max-height: 90vh;
  overflow-y: auto;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 16px;
  background: var(--qb-surface, #fff);
  box-shadow: 0 22px 55px rgba(37, 16, 50, 0.18);
  padding: 22px 24px;
}

.modal-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.modal-header h2 {
  margin: 5px 0 0;
  font-size: 21px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
}

.modal-close {
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 9px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
}

.modal-status { margin: 12px 0 18px; }

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin: 0;
}

.detail-grid > div {
  padding: 12px 13px;
  border: 1px solid var(--qb-border-light, #f0eaf4);
  border-radius: 10px;
  background: var(--qb-surface-soft, #f8f5fa);
  min-width: 0;
}

.detail-grid dt {
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
  margin-bottom: 4px;
}

.detail-grid dd {
  margin: 0;
  font-size: 13px;
  font-weight: 700;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.modal-done {
  padding: 9px 18px;
  border: 0;
  border-radius: 9px;
  background: var(--qb-primary, #453d89);
  color: #fff;
  font: inherit;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.modal-done:hover { background: var(--qb-primary-dark, #3a3375); }

/* Responsive */
@media (max-width: 1180px) {
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 960px) {
  .main-content { margin-left: 0; }
  .content-container { padding: 16px 16px 36px; }
  .page-header { align-items: flex-start; }
  .search-box input { width: 220px; }
}

@media (max-width: 650px) {
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .summary-card { padding: 14px; }
  .summary-value { font-size: 22px; }
  .spotlight-card { align-items: flex-start; flex-wrap: wrap; }
  .spotlight-meta { justify-content: flex-start; width: 100%; }
  .toolbar-tools, .search-box, .search-box input { width: 100%; }
  .toolbar-bottom { align-items: flex-start; }
  .day-chips { width: 100%; justify-content: space-between; }
  .day-chip { flex: 1; min-width: 0; }
  .panel-legend { gap: 10px; }
  .legend-hint { margin-left: 0; width: 100%; }
  .agenda-time { width: 80px; flex-basis: 80px; }
  .agenda-card-meta { gap: 6px 12px; }
  .detail-grid { grid-template-columns: 1fr; }
  .timetable-panel { padding: 14px; }
  .stacked-card { gap: 8px; padding: 9px 10px; }
  .stacked-time { min-width: 66px; }
}
</style>
