<template>
  <div class="app-shell">

    <main class="main">

      <div class="content portal-home">

        

        <!-- =================================================
             LOADING / ROLE NOT RESOLVED YET
             The role split below must not flash the staff
             dashboard for students/instructors while the context
             request is still in flight.
        ================================================== -->
        <template v-if="loading">

          <section class="hero">

            <div class="hero-content">

              <div class="hero-label">
                <span></span>
                EDUCATION PORTAL
              </div>

              <h2>
                Loading your dashboard…
              </h2>

              <p>
                Fetching your role and the latest data from the backend.
              </p>

            </div>

          </section>

        </template>

        <!-- Show context errors instead of an endless loading screen. -->
        <template v-else-if="!context">
          <section class="hero">
            <div class="hero-content">
              <div class="hero-label">
                <span></span>
                EDUCATION PORTAL
              </div>

              <h2>Dashboard could not load</h2>

              <p>
                {{ error || 'Unable to determine your user role. Please try again.' }}
              </p>

              <button type="button" @click="refreshDashboard">
                Try again
              </button>
            </div>
          </section>
        </template>

        <!-- =================================================
             INSTRUCTOR DASHBOARD (own groups + students only)
        ================================================== -->
        

        <!-- =================================================
             ADMIN DASHBOARD (staff only)
             isStudent/isInstructor are both false for an
             unresolved context, so this branch is gated on
             isStaff instead of !isStudent.
        ================================================== -->
        <template v-else-if="isStaff">

        <!-- =================================================
             GREETING + FILTERS
        ================================================== -->
        <section class="dashboard-topbar">

          <article class="dashboard-overview-card">

            <div class="dashboard-greeting">

              <h2>
                {{ greeting }}
                <span>👋</span>
              </h2>

              <p>
                A live overview of students, teaching staff,
                fee collection and attendance.
              </p>
            </div>

          <aside class="quick-actions-panel">
            <h3>Quick Actions</h3>

            <div class="quick-actions-list">
              <a
                v-for="action in quickActions"
                :key="action.title"
                :href="action.href"
                class="quick-action-card"
                @click.prevent="navigateToDesk(action.href)"
              >
                <div :class="['quick-action-icon', action.iconClass]">
                  {{ action.icon }}
                </div>

                <div>
                  <strong>{{ action.title }}</strong>
                </div>

                <b>→</b>
              </a>
            </div>
          </aside>

          </article>

        <section class="toolbar-panel admin-filter-panel">

          <div class="toolbar-header">

            <div>
              <span class="eyebrow">
                FILTERS
              </span>

              <h3>
                Reporting period
              </h3>
            </div>

            <span
              v-if="hasCustomAdminRange"
              class="filter-badge"
            >
              Filtered
            </span>

          </div>

          <div class="toolbar-fields">

            <label class="filter-field">
              <span>Start date</span>

              <input
                v-model="adminFilters.startDate"
                type="date"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              />
            </label>

            <label class="filter-field">
              <span>End date</span>

              <input
                v-model="adminFilters.endDate"
                type="date"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              />
            </label>

            <label class="filter-field">
              <span>Academic year</span>

              <select
                v-model="adminAttendanceFilters.academicYear"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              >
                <option value="">All years</option>

                <option
                  v-for="option in adminFilterOptions.academic_years"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </label>

            <label class="filter-field">
              <span>Academic term</span>

              <select
                v-model="adminAttendanceFilters.academicTerm"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              >
                <option value="">All terms</option>

                <option
                  v-for="option in adminFilterOptions.academic_terms"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </label>

            <label class="filter-field">
              <span>Program</span>

              <select
                v-model="adminAttendanceFilters.program"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              >
                <option value="">All programs</option>

                <option
                  v-for="option in adminFilterOptions.programs"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </label>

            <label class="filter-field">
              <span>Student group</span>

              <select
                v-model="adminAttendanceFilters.studentGroup"
                :disabled="adminLoading"
                @change="applyAdminFilter"
              >
                <option value="">All groups</option>

                <option
                  v-for="option in adminFilterOptions.student_groups"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </label>

          </div>

          <div class="toolbar-actions">

            <button
              type="button"
              class="secondary-btn"
              :disabled="adminLoading"
              @click="resetAdminFilters"
            >
              Reset
            </button>

            <span
              v-if="adminLoading"
              class="filter-status"
              role="status"
            >
              Updating…
            </span>

          </div>

          <p
            v-if="filterError"
            class="filter-error"
            role="alert"
          >
            {{ filterError }}
          </p>

        </section>

        </section>

        <!-- =================================================
             ERROR
        ================================================== -->
        <div
          v-if="error"
          class="error-alert"
        >
          <strong>
            Dashboard error
          </strong>

          <span>
            {{ error }}
          </span>

          <button
            type="button"
            @click="refreshDashboard"
          >
            Try again
          </button>
        </div>

        <div
          v-if="teacherAttendanceNotice"
          class="teacher-attendance-notice"
          role="status"
        >
          {{ teacherAttendanceNotice }}
        </div>

        <!-- =================================================
             SUMMARY CARDS
        ================================================== -->
        <section
          class="stats-grid"
          :class="{ 'is-updating': adminLoading }"
        >

          <!-- Card 1 — Students -->
          <article
            class="stat-card blue-card clickable-card"
            role="link"
            tabindex="0"
            aria-label="Open the student list"
            @click="navigateToDesk('/desk/student')"
            @keydown.enter.prevent="navigateToDesk('/desk/student')"
            @keydown.space.prevent="navigateToDesk('/desk/student')"
          >

            <div class="stat-card-top">
              <div class="stat-icon blue">
                ♙
              </div>

              <span class="stat-tag">
                STUDENTS
              </span>
            </div>

            <div class="stat-body tri-metric">

              <div>
                <span>
                  Total Students
                </span>

                <strong>
                  {{ adminStats.students.total }}
                </strong>
              </div>

              <div
                class="stat-metric-action"
                role="button"
                tabindex="0"
                aria-label="Open present students"
                @click.stop="openStudentDrilldown('Present')"
                @keydown.enter.stop.prevent="openStudentDrilldown('Present')"
                @keydown.space.stop.prevent="openStudentDrilldown('Present')"
              >
                <span>
                  Present
                </span>

                <strong>
                  {{ adminStats.students.present_records }}
                </strong>
              </div>

              <div
                class="stat-metric-action"
                role="button"
                tabindex="0"
                aria-label="Open absent students"
                @click.stop="openStudentDrilldown('Absent')"
                @keydown.enter.stop.prevent="openStudentDrilldown('Absent')"
                @keydown.space.stop.prevent="openStudentDrilldown('Absent')"
              >
                <span>
                  Absent
                </span>

                <strong>
                  {{ adminStats.students.absent_records }}
                </strong>
              </div>

            </div>

            <div v-if="adminStats.trends.students.length" class="stat-spark">
              <Sparkline
                :values="adminStats.trends.students"
                :aria-label="'Students present per month trend'"
                :width="120"
                :height="32"
              />
            </div>

            <div class="stat-footer">
              <span class="green-dot"></span>

              Enabled students ·
              attendance {{ adminRangeLabel || 'this month' }}
            </div>

            <div class="card-glow blue-glow"></div>

          </article>

          <!-- Card 2 — Teachers -->
          <article
            class="stat-card green-card clickable-card"
            role="link"
            tabindex="0"
            aria-label="Open the instructor list"
            @click="navigateToDesk('/desk/instructor')"
            @keydown.enter.prevent="navigateToDesk('/desk/instructor')"
            @keydown.space.prevent="navigateToDesk('/desk/instructor')"
          >

            <div class="stat-card-top">
              <div class="stat-icon green">
                ★
              </div>

              <span class="stat-tag green-tag">
                TEACHERS
              </span>
            </div>

            <div class="stat-body tri-metric">

              <div>
                <span>
                  Total Teachers
                </span>

                <strong>
                  {{ adminStats.teachers.total }}
                </strong>
              </div>

              <div
                class="stat-metric-action"
                role="button"
                tabindex="0"
                aria-label="Open present teachers"
                @click.stop="openTeacherDrilldown('Present')"
                @keydown.enter.stop.prevent="openTeacherDrilldown('Present')"
                @keydown.space.stop.prevent="openTeacherDrilldown('Present')"
              >
                <span>
                  Present
                </span>

                <strong>
                  {{ adminStats.teachers.present_records }}
                </strong>
              </div>

              <div
                class="stat-metric-action"
                role="button"
                tabindex="0"
                aria-label="Open absent teachers"
                @click.stop="openTeacherDrilldown('Absent')"
                @keydown.enter.stop.prevent="openTeacherDrilldown('Absent')"
                @keydown.space.stop.prevent="openTeacherDrilldown('Absent')"
              >
                <span>
                  Absent
                </span>

                <strong>
                  {{ adminStats.teachers.absent_records }}
                </strong>
              </div>

            </div>

            <div v-if="adminStats.trends.teachers.length" class="stat-spark">
              <Sparkline
                :values="adminStats.trends.teachers"
                :aria-label="'Teachers present per month trend'"
                :width="120"
                :height="32"
                color="var(--qb-sparkline-color-alt, var(--qb-brand-mid, #7b4fa5))"
              />
            </div>

            <div
              class="stat-footer"
              :title="adminStats.teachers.note"
            >
              <span class="orange-dot"></span>

              <template v-if="adminStats.teachers.present_available">
                Active instructors ·
                {{ adminStats.teachers.linked_employees }}
                linked to HR attendance
              </template>

              <template v-else>
                {{ adminStats.teachers.note }}
              </template>
            </div>

            <div class="card-glow green-glow"></div>

          </article>

          <!-- Card 3 — Fees -->
          <article
            class="stat-card orange-card clickable-card"
            role="link"
            tabindex="0"
            aria-label="Open education sales invoices"
            @click="navigateToDesk('/desk/sales-invoice')"
            @keydown.enter.prevent="navigateToDesk('/desk/sales-invoice')"
            @keydown.space.prevent="navigateToDesk('/desk/sales-invoice')"
          >

            <div class="stat-card-top">
              <div class="stat-icon orange">
                ₹
              </div>

              <span class="stat-tag orange-tag">
                FEES
              </span>
            </div>

            <div class="stat-body dual-metric">

              <div>
                <span>
                  Fees Collected
                </span>

                <strong>
                  {{
                    formatCompactCurrency(
                      adminStats.fees.collected
                    )
                  }}
                </strong>
              </div>

              <div>
                <span>
                  Outstanding Fees
                </span>

                <strong>
                  {{
                    formatCompactCurrency(
                      adminStats.fees.outstanding
                    )
                  }}
                </strong>
              </div>

            </div>

            <div v-if="adminStats.trends.fees.length" class="stat-spark">
              <Sparkline
                :values="adminStats.trends.fees"
                :aria-label="'Fees collected per month trend'"
                :width="120"
                :height="32"
                color="var(--qb-sparkline-color-alt, var(--qb-brand-mid, #7b4fa5))"
              />
            </div>

            <div class="stat-footer">
              <span
                :class="
                  adminStats.fees.outstanding > 0
                    ? 'orange-dot'
                    : 'green-dot'
                "
              ></span>

              {{ adminPeriodLabel || 'Posted payments' }}
            </div>

            <div class="card-glow orange-glow"></div>

          </article>

          <!-- Card 4 — Attendance -->
          <article
            class="stat-card purple-card clickable-card"
            role="link"
            tabindex="0"
            aria-label="Open student attendance"
            @click="navigateToDesk('/desk/education/student-attendance')"
            @keydown.enter.prevent="navigateToDesk('/desk/education/student-attendance')"
            @keydown.space.prevent="navigateToDesk('/desk/education/student-attendance')"
          >

            <div class="stat-card-top">
              <div class="stat-icon purple">
                %
              </div>

              <span class="stat-tag purple-tag">
                ATTENDANCE
              </span>
            </div>

            <div class="stat-body">
              <span>
                Student attendance
              </span>

              <strong v-if="adminStats.attendance.available">
                {{ adminStats.attendance.percentage }}%
              </strong>

              <strong v-else class="na-value">
                No records
              </strong>
            </div>

            <div v-if="adminStats.trends.attendance.length" class="stat-spark">
              <Sparkline
                :values="adminStats.trends.attendance"
                :aria-label="'Attendance percentage per month trend'"
                :width="120"
                :height="32"
                color="var(--qb-sparkline-color-alt, var(--qb-brand-mid, #7b4fa5))"
              />
            </div>

            <div class="stat-footer">
              <span class="green-dot"></span>

              <template v-if="adminStats.attendance.available">
                {{ adminStats.attendance.present_days }}
                of {{ adminStats.attendance.recorded_days }}
                student-days present ·
                {{ adminStats.attendance.absent_students }}
                students absent
              </template>

              <template v-else>
                No submitted attendance in this period
              </template>
            </div>

            <div class="card-glow purple-glow"></div>

          </article>

        </section>

        <!-- =================================================
             CHARTS
        ================================================== -->
        <section
          class="dashboard-layout"
          :class="{ 'is-updating': adminLoading }"
        >

          <div class="dashboard-main">

            <!-- =============================================
                 CHART 1 — FEES COLLECTED
            ============================================== -->
            <article class="panel chart-panel fees-collected-panel">

              <div class="panel-header">

                <div class="panel-title">

                  <div class="panel-icon blue">
                    ₹
                  </div>

                  <div>
                    <h3>
                      Fees Collected
                    </h3>

                    <p>
                      Monthly payment allocations
                      · {{ adminPeriodLabel }}
                    </p>
                  </div>

                </div>

                <div class="panel-total">
                  <span>
                    TOTAL COLLECTED
                  </span>

                  <strong>
                    {{ formatCurrency(adminStats.fees.collected) }}
                  </strong>
                </div>

              </div>

              <ApexChart
                v-if="adminStats.charts.fees_collected.length"
                :options="feesChartOptions"
              />

              <div
                v-else
                class="chart-empty"
              >
                No fee collection data available for this period.
              </div>

            </article>

            <!-- =============================================
                 CHART 2 — ATTENDANCE
            ============================================== -->
            <article class="panel chart-panel">

              <div class="panel-header">

                <div class="panel-title">

                  <div class="panel-icon purple">
                    %
                  </div>

                  <div>
                    <h3>
                      Attendance
                    </h3>

                    <p>
                      Monthly present vs absent students
                      · {{ adminPeriodLabel }}
                    </p>
                  </div>

                </div>

                <div class="panel-total">
                  <span>
                    OVERALL
                  </span>

                  <strong v-if="adminStats.attendance.available">
                    {{ adminStats.attendance.percentage }}%
                  </strong>

                  <strong v-else>
                    —
                  </strong>

                  <strong
                    v-if="adminStats.attendance.available"
                    class="attendance-totals"
                  >
                    <span>Present {{ attendanceTotals.present }}</span>
                    <i aria-hidden="true">·</i>
                    <span>Absent {{ attendanceTotals.absent }}</span>
                  </strong>
                </div>

              </div>

              <ApexChart
                v-if="hasAttendanceChartData"
                :options="attendanceChartOptions"
              />

              <div
                v-else
                class="chart-empty"
              >
                No submitted attendance records for this period.
              </div>

            </article>

          </div>

        </section>

        </template>

        <StudentDashboard v-else-if="isStudent" />  

      </div>

    </main>

  </div>
</template>

<script>
import StudentDashboard from '@/pages/StudentDashboard.vue'
import Sparkline from '@/components/Sparkline.vue'
import ApexChart from '@/components/ApexChart.vue'
import { apiGet } from '@/lib/api'
import { getContext, isInstructorUser, isStaffUser, isStudentUser } from '@/lib/context'
import { dashboardListUrl } from '@/lib/desk'

/*
 * Default reporting window: the 1st of the current month through today.
 *
 * Matches the backend default of dashboard.get_admin_dashboard, so the
 * date inputs always show the range the dashboard is actually using and
 * Reset returns to that same window instead of clearing it.
 */
function defaultAdminRange() {
  const today = new Date()
  const start = new Date(today.getFullYear(), today.getMonth(), 1)

  const toIso = date =>
    `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(
      date.getDate()
    ).padStart(2, '0')}`

  return { start: toIso(start), end: toIso(today) }
}

export default {
  name: 'Home',

  components: {
    StudentDashboard,
    Sparkline,
    ApexChart,
  },

  data() {
    const adminRange = defaultAdminRange()

    return {
      loading: true,

      error: null,

      context: null,

      studentDashboard: null,

      dashboard: {
        mode: null,
      },

      adminStats: {
        period: null,

        students: {
          total: 0,
          present: 0,
          absent: 0,
          present_records: 0,
          absent_records: 0,
          present_today: 0,
          attendance_date: '',
        },

        teachers: {
          total: 0,
          present: 0,
          absent: 0,
          present_records: 0,
          absent_records: 0,
          linked_employees: 0,
          present_available: false,
          note: '',
        },

        fees: {
          collected: 0,
          outstanding: 0,
        },

        attendance: {
          percentage: null,
          present_days: 0,
          absent_days: 0,
          recorded_days: 0,
          absent_records: 0,
          absent_students: 0,
          available: false,
        },

        charts: {
          fees_collected: [],
          attendance: [],
        },

        trends: {
          students: [],
          teachers: [],
          fees: [],
          attendance: [],
        },
      },

      quickActions: [
        {
          title: 'Add Student Application',
          href: '/desk/student-applicant/new-student-applicant-prmpkqagiy',
          icon: '✎',
          iconClass: 'application',
        },
        {
          title: 'Add Teacher',
          href: '/desk/instructor/new-instructor-tmjocfaadi',
          icon: '★',
          iconClass: 'teacher',
        },
        {
          title: 'Fee Reports',
          href: '/desk/query-report/Student%20Fee%20Collection',
          icon: '₹',
          iconClass: 'fees',
        },
      ],

      adminFilters: {
        startDate: adminRange.start,
        endDate: adminRange.end,
      },

      adminAppliedRange: {
        start: '',
        end: '',
      },

      adminLoading: false,

      adminRequestSeq: 0,

      adminAttendanceFilters: {
        academicYear: '',
        academicTerm: '',
        program: '',
        studentGroup: '',
      },

      adminAppliedFilters: {
        academicYear: '',
        academicTerm: '',
        program: '',
        studentGroup: '',
      },

      adminFilterOptions: {
        academic_years: [],
        academic_terms: [],
        programs: [],
        student_groups: [],
      },

      filterError: null,

      teacherAttendanceNotice: '',

      profileTabs: ['Personal', 'Contact', 'Academic'],

      activeProfileTab: 'Personal',

      profilePhotoBroken: false,

    }
  },

  computed: {
    isStudent() {
      if (this.context) {
        return isStudentUser(this.context)
      }

      return this.dashboard?.mode === 'student'
    },

    isInstructor() {
      if (this.context) {
        return isInstructorUser(this.context)
      }

      return this.dashboard?.mode === 'instructor'
    },

    isStaff() {
      if (this.context) {
        return isStaffUser(this.context)
      }

      return this.dashboard?.mode === 'staff'
    },

    instructorGroups() {
      return Array.isArray(this.dashboard?.groups)
        ? this.dashboard.groups
        : []
    },

    instructorToday() {
      return Array.isArray(this.dashboard?.today_sessions)
        ? this.dashboard.today_sessions
        : []
    },

    instructorPendingLeaves() {
      return Array.isArray(this.dashboard?.pending_leave_requests)
        ? this.dashboard.pending_leave_requests.slice(0, 10)
        : []
    },

    instructorStudentsCount() {
      return this.dashboard?.students_count || 0
    },

    instructorSessionsCount() {
      return this.dashboard?.sessions_count || 0
    },

    instructorAttendance() {
      return this.dashboard?.attendance || {}
    },

    studentProfile() {
      return (
        this.studentDashboard?.profile ||
        this.context?.student ||
        {}
      )
    },

    studentDisplayName() {
      return (
        this.studentProfile.student_name ||
        this.context?.full_name ||
        'Student'
      )
    },

    studentInitials() {
      return this.getInitials(this.studentDisplayName)
    },

    profilePhoto() {
      if (this.profilePhotoBroken) {
        return ''
      }

      return this.studentProfile.image || ''
    },

    profileFullName() {
      const parts = [
        this.studentProfile.first_name,
        this.studentProfile.middle_name,
        this.studentProfile.last_name,
      ].filter(Boolean)

      if (parts.length) {
        return parts.join(' ')
      }

      return (
        this.studentProfile.student_name ||
        this.context?.full_name ||
        ''
      )
    },

    primaryGuardian() {
      const guardians = this.studentProfile.guardians

      if (Array.isArray(guardians) && guardians.length) {
        return guardians[0]
      }

      return {}
    },

    profileAddress() {
      const parts = [
        this.studentProfile.address_line_1,
        this.studentProfile.address_line_2,
        this.studentProfile.city,
        this.studentProfile.state,
        this.studentProfile.pincode,
        this.studentProfile.country,
      ].filter(Boolean)

      return parts.join(', ')
    },

    profileGroups() {
      const groups = this.studentProfile.groups

      return Array.isArray(groups) ? groups : []
    },

    studentAttendance() {
      return this.studentDashboard?.attendance || {}
    },

    studentFees() {
      return this.studentDashboard?.fees || {}
    },

    studentFeesRows() {
      const rows = this.studentFees.fees

      return Array.isArray(rows) ? rows.slice(0, 6) : []
    },

    studentUpcoming() {
      const rows = this.studentDashboard?.timetable

      return Array.isArray(rows) ? rows.slice(0, 6) : []
    },

    studentLeaveRows() {
      const rows = this.studentDashboard?.leave_applications

      return Array.isArray(rows) ? rows.slice(0, 6) : []
    },

    pendingLeaveCount() {
      return this.studentLeaveRows.filter(
        row => row.status === 'Pending'
      ).length
    },

    nextClassLabel() {
      const session = this.studentUpcoming[0]

      if (!session) {
        return 'None scheduled'
      }

      return `${this.formatDate(session.date)} ${session.fromTime || ''}`
    },

    adminPeriodLabel() {
      const period = this.adminStats?.period

      if (!period?.from_date || !period?.to_date) {
        return ''
      }

      return `${period.label} · ${this.formatDate(period.from_date)} – ${this.formatDate(period.to_date)}`
    },

    adminRangeLabel() {
      const period = this.adminStats?.period

      if (!period?.from_date || !period?.to_date) {
        return ''
      }

      return `${this.formatDate(period.from_date)} – ${this.formatDate(period.to_date)}`
    },

    hasCustomAdminRange() {
      if (this.adminStats?.period?.source === 'custom') {
        return true
      }

      return Boolean(
        this.adminAppliedFilters.academicYear ||
        this.adminAppliedFilters.academicTerm ||
        this.adminAppliedFilters.program ||
        this.adminAppliedFilters.studentGroup
      )
    },

    chartFeesMax() {
      const series = this.adminStats?.charts?.fees_collected || []

      return series.reduce(
        (max, month) =>
          Math.max(max, Number(month.amount) || 0),
        0
      )
    },

    feesChartAxis() {
      const max = this.chartFeesMax

      return [
        this.formatCompactCurrency(max),
        this.formatCompactCurrency(max * 0.75),
        this.formatCompactCurrency(max * 0.5),
        this.formatCompactCurrency(max * 0.25),
        '0',
      ]
    },

    attendanceChartMax() {
      const series = this.adminStats?.charts?.attendance || []

      return series.reduce(
        (max, month) =>
          Math.max(
            max,
            Number(month.present_days) || 0,
            Number(month.absent_days) || 0
          ),
        0
      )
    },

    attendanceChartAxis() {
      const max = this.attendanceChartMax

      return [
        this.formatChartCount(max),
        this.formatChartCount(max * 0.75),
        this.formatChartCount(max * 0.5),
        this.formatChartCount(max * 0.25),
        '0',
      ]
    },

    attendanceTotals() {
      const attendance = this.adminStats?.attendance || {}

      const present = Number(attendance.present_days) || 0
      const absent = Number(attendance.absent_days) || 0

      if (present || absent) {
        return { present, absent }
      }

      const series = this.adminStats?.charts?.attendance || []

      return series.reduce(
        (totals, month) => {
          totals.present += Number(month.present_days) || 0
          totals.absent += Number(month.absent_days) || 0

          return totals
        },
        { present: 0, absent: 0 }
      )
    },

    hasAttendanceChartData() {
      const series = this.adminStats?.charts?.attendance || []

      return series.some(
        month =>
          (Number(month.present_days) || 0) +
            (Number(month.absent_days) || 0) >
          0
      )
    },

    feesChartOptions() {
      const series = this.adminStats?.charts?.fees_collected || []

      return {
        series: [
          {
            name: 'Fees Collected',
            data: series.map(month => Number(month.amount) || 0),
          },
        ],

        chart: {
          height: 350,
          type: 'line',
          zoom: { enabled: false },
          toolbar: { show: false },
          background: 'transparent',
        },

        dataLabels: { enabled: false },

        stroke: { curve: 'straight' },

        xaxis: {
          categories: series.map(
            month => month.short || month.label || month.month
          ),
        },

        yaxis: {
          labels: {
            formatter: value => this.formatCompactCurrency(value),
          },
        },

        tooltip: {
          y: {
            formatter: value => this.formatCurrency(value),
          },
        },
      }
    },

    attendanceChartOptions() {
      const series = this.adminStats?.charts?.attendance || []

      return {
        series: [
          {
            name: 'Present',
            data: series.map(month => Number(month.present_days) || 0),
          },
          {
            name: 'Absent',
            data: series.map(month => Number(month.absent_days) || 0),
          },
        ],

        chart: {
          type: 'bar',
          height: 350,
          toolbar: { show: false },
          background: 'transparent',
        },

        plotOptions: {
          bar: {
            horizontal: false,
            columnWidth: '55%',
          },
        },

        dataLabels: { enabled: false },

        stroke: {
          show: true,
          width: 2,
          colors: ['transparent'],
        },

        xaxis: {
          categories: series.map(
            month => month.short || month.label || month.month
          ),
        },

        yaxis: {
          title: { text: 'Students' },
        },

        fill: { opacity: 1 },

        tooltip: {
          y: {
            formatter: value => `${value} students`,
          },
        },
      }
    },

    greeting() {
      const hour = new Date().getHours()

      if (hour >= 5 && hour < 12) {
        return 'Good morning'
      }

      if (hour >= 12 && hour < 17) {
        return 'Good afternoon'
      }

      if (hour >= 17 && hour < 21) {
        return 'Good evening'
      }

      return 'Good night'
    },
  },

  mounted() {
  var self = this
  this.loadDashboard()
  this.$nextTick(() => {
    this.reportDashboardHeight()
  })

  this._dashboardResizeObserver = new ResizeObserver(() => {
    this.reportDashboardHeight()
  })

  this._dashboardResizeObserver.observe(this.$el)
  window.addEventListener('resize', this.reportDashboardHeight)
},

beforeUnmount() {
  if (this._dashboardResizeObserver) {
    this._dashboardResizeObserver.disconnect()
  }

  window.removeEventListener('resize', this.reportDashboardHeight)
},

  methods: {
    
reportDashboardHeight() {
  this.$nextTick(() => {
    const height = Math.ceil(
      Math.max(
        this.$el.scrollHeight,
        this.$el.offsetHeight
      )
    )

    window.parent.postMessage(
      {
        type: 'education-dashboard-height',
        height
      },
      window.location.origin
    )
  })
},

    async refreshDashboard() {
      await this.loadDashboard()
    },

    async fetchJson(url) {
      const response = await fetch(
        url,
        {
          credentials: 'include',

          headers: {
            Accept: 'application/json',
          },
        }
      )

      let result = null

      try {
        result = await response.json()
      } catch (jsonError) {
        throw new Error(
          `Invalid response received from ${url}`
        )
      }

      if (!response.ok) {
        throw new Error(
          result?.exception ||
          result?.message ||
          `Request failed with status ${response.status}`
        )
      }

      return result
    },
    async loadDashboard() {
      this.loading = true
      this.error = null

      try {
        this.context = await getContext()

        // StudentDashboard.vue loads student data independently.
        if (isStudentUser(this.context)) {
          this.dashboard = {
            ...this.dashboard,
            mode: 'student',
          }
          return
        }

        if (isStaffUser(this.context)) {
          await this.loadAdminFilterOptions()
          await this.loadAdminStats()

          this.dashboard = {
            ...this.dashboard,
            mode: 'staff',
          }
          return
        }

        // Instructor dashboard remains loaded by Home.vue.
        const dashboardResult = await this.fetchJson(
          '/api/method/frontend_custom_app.api.education.get_dashboard'
        )

        if (dashboardResult?.message) {
          this.dashboard = {
            ...this.dashboard,
            ...dashboardResult.message,
          }
        }
      } catch (error) {
        console.error('Dashboard API error:', error)
        this.error =
          error?.message ||
          'Unable to load dashboard data.'
      } finally {
        this.loading = false
      }
    },

    async loadAdminStats() {
      /*
       * Each request takes a sequence number. Only the newest
       * request may write into adminStats, so a slow, stale
       * response can never overwrite a newer filter selection.
       */
      const requestId = ++this.adminRequestSeq

      this.adminLoading = true
      this.filterError = null

      try {
        const params = new URLSearchParams()

        if (this.adminAppliedRange.start) {
          params.set('start_date', this.adminAppliedRange.start)
        }

        if (this.adminAppliedRange.end) {
          params.set('end_date', this.adminAppliedRange.end)
        }

        var applied = this.adminAppliedFilters
        if (applied.academicYear) {
          params.set('academic_year', applied.academicYear)
        }
        if (applied.academicTerm) {
          params.set('academic_term', applied.academicTerm)
        }
        if (applied.program) {
          params.set('program', applied.program)
        }
        if (applied.studentGroup) {
          params.set('student_group', applied.studentGroup)
        }

        const query = params.toString()
          ? `?${params.toString()}`
          : ''

        const adminResult = await this.fetchJson(
          `/api/method/frontend_custom_app.api.dashboard.get_admin_dashboard${query}`
        )

        if (requestId !== this.adminRequestSeq) {
          return
        }

        this.adminStats = this.normalizeAdminStats(
          adminResult?.message
        )
      } catch (error) {
        if (requestId !== this.adminRequestSeq) {
          return
        }

        console.error('Dashboard API error:', error)
        this.error =
          error?.message ||
          'Unable to load dashboard data.'
      } finally {
        if (requestId === this.adminRequestSeq) {
          this.adminLoading = false
        }
      }
    },

    applyAdminFilter() {
      this.filterError = null

      const start = String(this.adminFilters.startDate || '').trim()
      const end = String(this.adminFilters.endDate || '').trim()

      if (!start || !end) {
        this.filterError = 'Select both a start date and an end date.'
        return
      }

      const startParsed = new Date(start)
      const endParsed = new Date(end)

      if (
        Number.isNaN(startParsed.getTime()) ||
        Number.isNaN(endParsed.getTime())
      ) {
        this.filterError = 'Enter valid dates for both fields.'
        return
      }

      // ISO yyyy-mm-dd strings compare correctly as strings.
      if (start > end) {
        this.filterError = 'Start date must be on or before the end date.'
        return
      }

      this.adminAppliedRange = { start, end }
      this.adminAppliedFilters = {
        academicYear: this.adminAttendanceFilters.academicYear,
        academicTerm: this.adminAttendanceFilters.academicTerm,
        program: this.adminAttendanceFilters.program,
        studentGroup: this.adminAttendanceFilters.studentGroup,
      }
      this.loadAdminStats()
    },

    resetAdminFilters() {
      const adminRange = defaultAdminRange()

      this.filterError = null
      this.adminAppliedRange = { start: '', end: '' }
      this.adminFilters = {
        startDate: adminRange.start,
        endDate: adminRange.end,
      }
      this.adminAttendanceFilters = {
        academicYear: '',
        academicTerm: '',
        program: '',
        studentGroup: '',
      }
      this.adminAppliedFilters = {
        academicYear: '',
        academicTerm: '',
        program: '',
        studentGroup: '',
      }
      this.loadAdminStats()
    },

    activeAdminRange() {
      var period = this.adminStats?.period
      if (period && period.from_date && period.to_date) {
        return { start: period.from_date, end: period.to_date }
      }
      if (this.adminAppliedRange.start && this.adminAppliedRange.end) {
        return {
          start: this.adminAppliedRange.start,
          end: this.adminAppliedRange.end,
        }
      }
      return {
        start: this.adminFilters.startDate,
        end: this.adminFilters.endDate,
      }
    },

    filledAdminRange() {
      var range = this.activeAdminRange()
      var fallback = defaultAdminRange()

      return {
        start: range.start || fallback.start,
        end: range.end || fallback.end,
      }
    },

    attendanceListApiParams(status) {
      var params = new URLSearchParams()
      var range = this.filledAdminRange()
      var applied = this.adminAppliedFilters

      params.append('start_date', range.start)
      params.append('end_date', range.end)
      params.append('status', status)
      params.append('docstatus', 'Submitted')

      if (applied.academicYear) {
        params.append('academic_year', applied.academicYear)
      }
      if (applied.academicTerm) {
        params.append('academic_term', applied.academicTerm)
      }
      if (applied.program) {
        params.append('program', applied.program)
      }
      if (applied.studentGroup) {
        params.append('student_group', applied.studentGroup)
      }

      return params.toString()
    },

    openStudentDrilldown(status) {
      var self = this
      var applied = this.adminAppliedFilters

      apiGet(
        '/api/method/frontend_custom_app.api.attendance_links.get_attendance_list_filters?' +
          this.attendanceListApiParams(status)
      )
        .then(function (payload) {
          var data = (payload && payload.message) || payload || {}
          var range = self.filledAdminRange()
          var filters = {}

          filters['Student Attendance.docstatus'] = data.docstatus || 1
          filters['Student Attendance.date'] = [
            'Between',
            [data.start_date || range.start, data.end_date || range.end],
          ]

          if (data.status) {
            filters['Student Attendance.status'] = data.status
          }

          var groups = data.student_groups || []
          if (groups.length) {
            filters['Student Attendance.student_group'] = ['in', groups]
          }

          self.navigateToDesk(dashboardListUrl('Student Attendance', filters))
        })
        .catch(function () {
          var range = self.filledAdminRange()
          var filters = {}

          filters['Student Attendance.docstatus'] = 1
          filters['Student Attendance.date'] = [
            'Between',
            [range.start, range.end],
          ]
          if (status) {
            filters['Student Attendance.status'] = status
          }
          if (applied.studentGroup) {
            filters['Student Attendance.student_group'] = [
              'in',
              [applied.studentGroup],
            ]
          }

          self.navigateToDesk(dashboardListUrl('Student Attendance', filters))
        })
    },

    openTeacherDrilldown(status) {
      var self = this

      self.teacherAttendanceNotice = ''

      apiGet(
        '/api/method/frontend_custom_app.api.attendance_links.get_attendance_list_filters?' +
          this.attendanceListApiParams(status)
      )
        .then(function (payload) {
          var data = (payload && payload.message) || payload || {}

          if (!data.available) {
            self.teacherAttendanceNotice = data.message || 'Teacher attendance is not available.'
            return
          }

          var range = self.filledAdminRange()
          var filters = {}

          filters['Attendance.docstatus'] = data.docstatus || 1
          filters['Attendance.attendance_date'] = [
            'Between',
            [data.start_date || range.start, data.end_date || range.end],
          ]
          if (data.status) {
            filters['Attendance.status'] = data.status
          }

          var employees = data.employees || []
          if (employees.length) {
            filters['Attendance.employee'] = ['in', employees]
          }

          self.navigateToDesk(dashboardListUrl('Attendance', filters))
        })
        .catch(function (error) {
          self.teacherAttendanceNotice = (error && error.message) || 'Teacher attendance is not available.'
        })
    },

    loadAdminFilterOptions() {
      var self = this

      return apiGet(
        '/api/method/frontend_custom_app.api.attendance_links.get_admin_attendance_filter_options'
      )
        .then(function (payload) {
          self.adminFilterOptions = {
            academic_years: payload.academic_years || [],
            academic_terms: payload.academic_terms || [],
            programs: payload.programs || [],
            student_groups: payload.student_groups || [],
          }
        })
        .catch(function () {
          self.adminFilterOptions = {
            academic_years: [],
            academic_terms: [],
            programs: [],
            student_groups: [],
          }
        })
    },

    navigateToDesk(path) {
      /*
       * The dashboard runs inside the Desk iframe; navigate the
       * top window so the whole desk changes page.
       */
      const target = window.top || window
      let destination = String(path || '')

      // Frappe v16 registers Education records at /desk/<doctype>;
      // accept app-prefixed Education links and normalize them.
      if (destination.startsWith('/desk/education/')) {
        destination = destination.replace(
          /^\/desk\/education\/(student-attendance|sales-invoice)(?=\/|$)/,
          '/desk/$1'
        )
      }

      try {
        target.location.href = destination
      } catch (error) {
        window.location.href = destination
      }
    },

    normalizeAdminStats(message) {
      const data =
        message && typeof message === 'object'
          ? message
          : {}

      return {
        period: data.period || null,

        students: {
          total: Number(data.students?.total) || 0,

          present: Number(data.students?.present) || 0,

          absent: Number(data.students?.absent) || 0,

          present_records:
            Number(data.students?.present_records) || 0,

          absent_records:
            Number(data.students?.absent_records) || 0,

          present_today:
            Number(data.students?.present_today) || 0,

          attendance_date:
            data.students?.attendance_date || '',
        },

        teachers: {
          total: Number(data.teachers?.total) || 0,

          present: Number(data.teachers?.present) || 0,

          absent: Number(data.teachers?.absent) || 0,

          present_records:
            Number(data.teachers?.present_records) || 0,

          absent_records:
            Number(data.teachers?.absent_records) || 0,

          linked_employees:
            Number(data.teachers?.linked_employees) || 0,

          present_available:
            !!data.teachers?.present_available,

          note: data.teachers?.note || '',
        },

        fees: {
          collected:
            Number(data.fees?.collected) || 0,

          outstanding:
            Number(data.fees?.outstanding) || 0,
        },

        attendance: {
          percentage:
            data.attendance?.percentage === null ||
            data.attendance?.percentage === undefined
              ? null
              : Number(data.attendance.percentage),

          present_days:
            Number(data.attendance?.present_days) || 0,

          absent_days:
            Number(data.attendance?.absent_days) || 0,

          recorded_days:
            Number(data.attendance?.recorded_days) || 0,

          absent_records:
            Number(data.attendance?.absent_records) || 0,

          absent_students:
            Number(data.attendance?.absent_students) || 0,

          available:
            !!data.attendance?.available,
        },

        charts: {
          fees_collected: Array.isArray(
            data.charts?.fees_collected
          )
            ? data.charts.fees_collected
            : [],

          attendance: Array.isArray(
            data.charts?.attendance
          )
            ? data.charts.attendance
            : [],
        },

        trends: {
          students: Array.isArray(data.trends?.students) ? data.trends.students : [],
          teachers: Array.isArray(data.trends?.teachers) ? data.trends.teachers : [],
          fees: Array.isArray(data.trends?.fees) ? data.trends.fees : [],
          attendance: Array.isArray(data.trends?.attendance) ? data.trends.attendance : [],
        },
      }
    },

    formatCurrency(value) {
      return new Intl.NumberFormat(
        'en-IN',
        {
          style: 'currency',
          currency: 'INR',
          maximumFractionDigits: 0,
        }
      ).format(
        Number(value) || 0
      )
    },

    formatCompactCurrency(value) {
      const amount =
        Number(value) || 0

      if (amount >= 10000000) {
        return `₹${(
          amount / 10000000
        ).toFixed(2)}Cr`
      }

      if (amount >= 100000) {
        return `₹${(
          amount / 100000
        ).toFixed(2)}L`
      }

      if (amount >= 1000) {
        return `₹${(
          amount / 1000
        ).toFixed(1)}K`
      }

      return this.formatCurrency(
        amount
      )
    },

    getFeesBarHeight(amount) {
      const series =
        this.adminStats?.charts?.fees_collected || []

      const maxAmount = series.reduce(
        (max, month) =>
          Math.max(max, Number(month.amount) || 0),
        0
      )

      if (!maxAmount) {
        return 3
      }

      if (!Number(amount)) {
        return 3
      }

      return Math.max(
        Math.round(
          (Number(amount) / maxAmount) * 100
        ),
        5
      )
    },

    getPresentBarHeight(count) {
      return this.getAttendanceBarHeight(count)
    },

    getAbsentBarHeight(count) {
      return this.getAttendanceBarHeight(count)
    },

    getAttendanceBarHeight(count) {
      const max = this.attendanceChartMax
      const value = Number(count)

      if (!max || !Number.isFinite(value) || value <= 0) {
        return 3
      }

      return Math.max(
        Math.min(Math.round((value / max) * 100), 100),
        5
      )
    },

    formatChartCount(value) {
      const amount = Math.round(Number(value) || 0)

      if (amount >= 100000) {
        return `${(amount / 1000).toFixed(0)}K`
      }

      return String(amount)
    },

    attendanceTooltip(month) {
      const present = Number(month.present_days) || 0
      const absent = Number(month.absent_days) || 0

      if (!present && !absent) {
        return `${month.label}: No records`
      }

      const percentage =
        month.percentage === null ||
        month.percentage === undefined
          ? null
          : Number(month.percentage)

      return (
        `${month.label}: Present ${present} · Absent ${absent}` +
        (percentage === null ? '' : ` · ${percentage}%`)
      )
    },

    getInitials(name) {
      if (!name) {
        return '?'
      }

      const words =
        String(name)
          .trim()
          .split(/\s+/)

      if (words.length === 1) {
        return words[0]
          .substring(0, 2)
          .toUpperCase()
      }

      return (
        words[0][0] +
        words[words.length - 1][0]
      ).toUpperCase()
    },

    formatDate(date) {
      if (!date) {
        return '-'
      }

      const parsed =
        new Date(date)

      if (
        Number.isNaN(
          parsed.getTime()
        )
      ) {
        return date
      }

      return parsed.toLocaleDateString(
        'en-IN',
        {
          day: '2-digit',
          month: 'short',
          year: 'numeric',
        }
      )
    },

    formatDateField(value) {
      if (!value) {
        return 'Not provided'
      }

      const parsed = new Date(value)

      if (Number.isNaN(parsed.getTime())) {
        return value
      }

      return parsed.toLocaleDateString(
        'en-IN',
        {
          day: '2-digit',
          month: 'short',
          year: 'numeric',
        }
      )
    },

    statusClass(status) {
      const value = String(status || '').toLowerCase()

      if (value === 'present' || value === 'paid' || value === 'approved') {
        return 'chip-green'
      }

      if (value === 'absent' || value === 'rejected') {
        return 'chip-red'
      }

      if (value === 'unpaid' || value === 'pending') {
        return 'chip-amber'
      }

      return ''
    },

    formatDay(date) {
      if (!date) {
        return '-'
      }

      const parsed =
        new Date(date)

      if (
        Number.isNaN(
          parsed.getTime()
        )
      ) {
        return '-'
      }

      return parsed
        .getDate()
        .toString()
        .padStart(2, '0')
    },

    formatMonth(date) {
      if (!date) {
        return '-'
      }

      const parsed =
        new Date(date)

      if (
        Number.isNaN(
          parsed.getTime()
        )
      ) {
        return '-'
      }

      return parsed
        .toLocaleDateString(
          'en-IN',
          {
            month: 'short',
          }
        )
        .toUpperCase()
    },

    formatTime(value) {
      if (!value) {
        return '-'
      }

      /*
       * Frappe time values can arrive as:
       *
       * 10:00:00
       *
       * or as a Python timedelta
       * serialized into seconds.
       */

      if (
        typeof value === 'string'
      ) {
        const parts =
          value.split(':')

        if (parts.length >= 2) {

          let hour =
            Number(parts[0]) || 0

          const minute =
            Number(parts[1]) || 0

          const suffix =
            hour >= 12
              ? 'PM'
              : 'AM'

          hour =
            hour % 12 || 12

          return `${hour}:${String(
            minute
          ).padStart(2, '0')} ${suffix}`
        }

        return value
      }

      if (
        typeof value === 'number'
      ) {

        const totalSeconds =
          Math.floor(value)

        const hours =
          Math.floor(
            totalSeconds / 3600
          )

        const minutes =
          Math.floor(
            (totalSeconds % 3600) / 60
          )

        const suffix =
          hours >= 12
            ? 'PM'
            : 'AM'

        const displayHour =
          hours % 12 || 12

        return `${displayHour}:${String(
          minutes
        ).padStart(2, '0')} ${suffix}`
      }

      return String(value)
    },
  },
}
</script>

<style scoped>

/* =========================================================
   MAIN
========================================================= */

.main {
  min-width: 0;
  margin-left: 0;
  width: 100%;
}
/* =========================================================
   GLOBAL
========================================================= */

*,
*::before,
*::after {
  box-sizing: border-box;
}

:global(html) {
  width: 100%;
  max-width: 100%;
  overflow-x: hidden;
}

:global(body) {
  width: 100%;
  max-width: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden;
  background: var(--qb-canvas, #f7f9fc);
}

:global(#app) {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  margin: 0;
  padding: 0;
}

/* =========================================================
   APP
========================================================= */

.app-shell {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  min-height: 100%;
  overflow-x: hidden;
  color: var(--qb-text, #1E1B33);
  background: var(--qb-canvas, #f7f9fc);
}

/* =========================================================
   MAIN
========================================================= */

.main {
  min-width: 0;
  margin-left: 0;
  width: 100%;
}
  .content {
  width: 100%;
  max-width: none;
  min-height: 0;
  box-sizing: border-box;

  margin: 0 auto;

  padding: 28px 24px 40px;
}

/* =========================================================
   HEADER
========================================================= */


.top-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 20px;

  padding: 20px 24px;
  margin-bottom: 24px;

  background: linear-gradient(105deg, #453D89, #C8499A);
  border-radius: 12px;
  color: #ffffff;
  box-sizing: border-box;
}

.breadcrumb {
  margin: 0 0 6px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 11px;
}


.breadcrumb span {
  margin: 0 5px;
}


.top-header h1 {
  margin: 0;
  color: #ffffff;
  font-size: 27px;
  font-weight: 800;
  letter-spacing: -0.03em;
}


.top-actions {
  display: flex;
  align-items: center;

  gap: 10px;
}

.live-indicator{
  display: flex;
  align-items: center;

  gap: 7px;

  padding: 8px 11px;

  border: 1px solid
    #FCEAF4;

  border-radius: 9px;

  color: #0369a1;

  background: var(--qb-surface-soft, #F8F7FC);

  font-size: 9px;
  font-weight: 700;
}

.live-indicator span {
  width: 6px;
  height: 6px;

  border-radius: 50%;

  background: #22c55e;

  box-shadow:
    0 0 0 3px
    rgba(34, 197, 94, 0.12);
}

.refresh-btn{
  display: flex;
  align-items: center;

  gap: 7px;

  padding: 9px 13px;

  border: 1px solid
    #dbe5ef;

  border-radius: 9px;

  color: var(--qb-text-soft, #334155);

  background: var(--qb-surface-soft, #f8f5fa);

  font-size: 10px;
  font-weight: 700;

  cursor: pointer;

  transition:
    background 0.2s ease,
    border-color 0.2s ease;
}

.refresh-btn:hover {
  background: var(--qb-canvas, #f8fafc);
  border-color: var(--qb-border-strong, #cbd5e1);
}

.refresh-btn:disabled {
  opacity: 0.65;
  cursor: default;
}

.refresh-btn span{
  font-size: 14px;
}

.refresh-btn .rotate {
  animation:
    spin 0.9s linear infinite;
}

/* =========================================================
   GREETING + FILTERS
========================================================= */

.dashboard-topbar {
  display: grid;
  grid-template-columns:
    repeat(2, minmax(0, 1fr));
  align-items: stretch;

  gap: 18px;

  min-width: 0;

  margin-top: 0;
}

.dashboard-overview-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;

  min-width: 0;
  padding: 14px 16px;

  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 18px;

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 8px 24px
    rgba(69, 61, 137, 0.08);
}

.dashboard-overview-card .dashboard-greeting {
  padding: 0;
}

.dashboard-topbar .admin-filter-panel {
  height: 100%;
  margin-top: 0;
}

.dashboard-overview-card .quick-actions-panel {
  margin-top: 12px;
  padding: 0;

  border: 0;
  border-radius: 0;

  background: transparent;
  box-shadow: none;
}

.quick-actions-list {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 11px;
}

.dashboard-topbar .quick-action-card {
  min-width: 0;
  margin-bottom: 0;
  padding: 13px;
}

.dashboard-topbar .quick-action-card > div:not(.quick-action-icon) {
  min-width: 0;
}

.dashboard-topbar .quick-action-card strong,
.dashboard-topbar .quick-action-card span {
  overflow-wrap: anywhere;
}

@media (max-width: 760px) {
  .dashboard-topbar {
    grid-template-columns: minmax(0, 1fr);
  }
}

.dashboard-greeting {
  display: flex;
  flex-direction: column;
  justify-content: center;

  min-width: 0;

  padding: 14px 4px;
}

.dashboard-greeting h2 {
  margin: 0;

  color: var(--qb-text, #321247);

  font-size: 30px;
  font-weight: 800;

  letter-spacing: -0.04em;
}

.dashboard-greeting h2 span {
  font-size: 25px;
}

.dashboard-greeting p {
  max-width: 590px;

  margin: 8px 0 0;

  color: var(--qb-muted, #75657d);

  font-size: 12px;
  line-height: 1.7;
}

/* Keep other portal hero sections on the normal theme surface. */
.hero {
  position: relative;

  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 30px;

  min-height: 160px;
  padding: 24px 32px;

  overflow: hidden;

  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 22px;

  color: var(--qb-text, #321247);

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 20px 50px
    rgba(30, 64, 175, 0.16);
}

.hero-content {
  position: relative;
  z-index: 2;

  max-width: 650px;
}

.hero-label{
  display: flex;
  align-items: center;

  gap: 7px;

  margin-bottom: 13px;

  color: #67e8f9;

  font-size: 9px;
  font-weight: 800;

  letter-spacing: 0.12em;
}

.hero-label span {
  width: 6px;
  height: 6px;

  border-radius: 50%;

  background: var(--theme-pink, #C8499A);
}

.hero h2{
  margin: 0;

  font-size: 30px;
  font-weight: 800;

  letter-spacing: -0.04em;
}

.hero h2 span{
  font-size: 25px;
}

.hero p{
  max-width: 590px;

  margin: 10px 0 16px;

  color: var(--qb-muted, #75657d);

  font-size: 12px;
  line-height: 1.7;
}

.hero-connected{
  display: flex;
  align-items: center;

  gap: 7px;

  color: var(--qb-muted, #94a3b8);

  font-size: 9px;
}

.connection-dot {
  width: 7px;
  height: 7px;

  border-radius: 50%;

  background: #22c55e;
}

.hero-metrics {
  position: relative;
  z-index: 2;

  display: flex;
  align-items: center;

  padding: 20px 23px;

  border: 1px solid
    rgba(255,255,255,0.1);

  border-radius: 16px;

  background: rgba(255,255,255,0.055);

  backdrop-filter: blur(10px);
}

.hero-metric {
  min-width: 95px;

  text-align: center;
}

.hero-metric span{
  display: block;

  margin-bottom: 5px;

  color: var(--qb-muted, #94a3b8);

  font-size: 8px;
  font-weight: 700;

  text-transform: uppercase;
}

.hero-metric strong{
  color: white;

  font-size: 20px;
}

.hero-divider {
  width: 1px;
  height: 34px;

  margin: 0 8px;

  background: rgba(255,255,255,0.1);
}

.hero-orb {
  position: absolute;

  border-radius: 50%;

  pointer-events: none;

  filter: blur(2px);
}

.orb-one {
  width: 220px;
  height: 220px;

  right: -60px;
  top: -100px;

  background: rgba(200, 73, 154, 0.15);
}

.orb-two {
  width: 180px;
  height: 180px;

  right: 230px;
  bottom: -130px;

  background: rgba(69, 61, 137, 0.16);
}

/* =========================================================
   ERROR
========================================================= */

.error-alert{
  display: grid;

  grid-template-columns:
    auto
    minmax(0, 1fr)
    auto;

  align-items: center;

  gap: 12px;

  margin: 16px 0;

  padding: 13px 15px;

  border: 1px solid
    var(--qb-danger-border, #fecaca);

  border-radius: 12px;

  color: #991b1b;

  background: var(--qb-danger-soft, #fef2f2);

  font-size: 10px;
}

.error-alert strong{
  font-size: 10px;
}

.error-alert span {
  color: #b91c1c;
}

.error-alert button{
  padding: 7px 10px;

  border: 0;

  border-radius: 7px;

  color: white;

  background: #dc2626;

  font-size: 9px;
  font-weight: 700;

  cursor: pointer;
}

.teacher-attendance-notice {
  margin: 16px 0;

  padding: 13px 15px;

  border: 1px solid var(--qb-border, #eceaf4);

  border-radius: 12px;

  color: var(--qb-text, #5b547d);

  background: var(--qb-surface, #ffffff);

  box-shadow: 0 8px 24px rgba(69, 61, 137, 0.08);

  font-size: 10px;
}

/* Retry button inside the "dashboard could not load" hero state
   (shown when the context request fails, instead of an endless
   loading screen). */
.hero-content button {
  margin-top: 18px;

  padding: 9px 16px;

  border: 0;

  border-radius: 999px;

  color: var(--qb-primary-text, #453D89);

  background: var(--qb-surface, #ffffff);

  font-size: 11px;
  font-weight: 800;

  cursor: pointer;
}

.hero-content button:hover {
  background: #f3f2ff;
}

/* =========================================================
   STATS
========================================================= */

.stats-grid {
  display: grid;

  grid-template-columns:
    repeat(4, minmax(0, 1fr));

  gap: 13px;

  margin-top: 18px;
}

.stat-card {
  position: relative;

  min-width: 0;
  min-height: 174px;

  padding: 17px;

  overflow: hidden;

  border: 1px solid
    var(--qb-border, #e2e8f0);

  border-radius: 16px;

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 6px 20px
    rgba(69, 61, 137, 0.035);
}

.stat-card-top {
  position: relative;
  z-index: 2;

  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat-icon{
  width: 35px;
  height: 35px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 10px;

  font-size: 14px;
  font-weight: 800;
}

.stat-icon.blue {
  color: #0369a1;
  background: var(--qb-surface-soft, #F3EFF9);
}

.stat-icon.green {
  color: #15803d;
  background: #dcfce7;
}

.stat-icon.orange {
  color: #c2410c;
  background: #ffedd5;
}

.stat-icon.purple {
  color: var(--qb-brand-violet, #6d28d9);
  background: var(--qb-surface-soft, #EDEBFA);
}

.stat-tag{
  padding: 4px 8px;

  border-radius: 6px;

  color: #0369a1;

  background: var(--qb-surface-soft, #F3EFF9);

  font-size: 10px;
  font-weight: 800;

  letter-spacing: 0.06em;
}

.green-tag {
  color: #15803d;
  background: #dcfce7;
}

.orange-tag {
  color: #c2410c;
  background: #ffedd5;
}

.purple-tag {
  color: var(--qb-brand-violet, #6d28d9);
  background: var(--qb-surface-soft, #EDEBFA);
}

.stat-body {
  position: relative;
  z-index: 2;

  margin-top: 25px;
}

.stat-body span{
  display: block;

  color: var(--qb-text-soft, #475569);

  font-size: 11px;

  line-height: 1.4;
}

.stat-body strong{
  display: block;

  margin-top: 5px;

  color: var(--qb-text, #1E1B33);

  font-size: 24px;
  font-weight: 800;

  letter-spacing: -0.03em;

  line-height: 1.15;
}

.stat-footer{
  position: relative;
  z-index: 2;

  display: flex;
  align-items: center;

  gap: 6px;

  margin-top: 14px;

  color: var(--qb-muted, #64748b);

  font-size: 10.5px;

  line-height: 1.5;
}

.green-dot,
.orange-dot {
  width: 6px;
  height: 6px;

  border-radius: 50%;
}

.green-dot {
  background: #22c55e;
}

.orange-dot {
  background: #f59e0b;
}

.trend-up {
  color: #16a34a;

  font-size: 13px;
  font-weight: 800;
}

.card-glow {
  position: absolute;

  width: 110px;
  height: 110px;

  right: -50px;
  bottom: -55px;

  border-radius: 50%;

  filter: blur(2px);
}

.blue-glow {
  background: rgba(200, 73, 154, 0.07);
}

.green-glow {
  background: rgba(34, 197, 94, 0.07);
}

.orange-glow {
  background: rgba(245, 158, 11, 0.07);
}

.purple-glow {
  background: rgba(200, 73, 154, 0.07);
}

/* =========================================================
   SECTION HEADINGS
========================================================= */

.section-heading {
  margin: 28px 0 13px;
}

.section-kicker{
  color: var(--qb-muted, #64748b);

  font-size: 8px;
  font-weight: 800;

  letter-spacing: 0.12em;
}

.section-heading h3{
  margin: 4px 0 4px;

  color: var(--qb-text, #1E1B33);

  font-size: 18px;
  font-weight: 800;
}

.section-heading p{
  margin: 0;

  color: var(--qb-muted, #94a3b8);

  font-size: 9px;
  line-height: 1.6;
}

/* =========================================================
   PANELS
========================================================= */

.panel {
  min-width: 0;

  padding: 17px;

  border: 1px solid
    var(--qb-border, #e2e8f0);

  border-radius: 16px;

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 5px 18px
    rgba(69, 61, 137, 0.035);
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 15px;

  margin-bottom: 15px;
}

.panel-title {
  display: flex;
  align-items: center;

  gap: 10px;

  min-width: 0;
}

.panel-icon {
  width: 34px;
  height: 34px;

  flex: 0 0 34px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 10px;

  font-size: 13px;
  font-weight: 800;
}

.panel-icon.blue {
  color: #0369a1;
  background: var(--qb-surface-soft, #F3EFF9);
}

.panel-icon.green {
  color: #15803d;
  background: #dcfce7;
}

.panel-icon.purple {
  color: var(--qb-brand-violet, #6d28d9);
  background: var(--qb-surface-soft, #EDEBFA);
}

.panel-icon.orange {
  color: #c2410c;
  background: #ffedd5;
}

.panel-icon.indigo {
  color: #4338ca;
  background: var(--qb-surface-soft, #eef2ff);
}

.panel-icon.teal {
  color: #0f766e;
  background: #ccfbf1;
}

.panel-title h3{
  margin: 0;

  color: var(--qb-text, #1e293b);

  font-size: 14px;
  font-weight: 800;

  line-height: 1.3;
}

.panel-title p{
  margin: 3px 0 0;

  color: var(--qb-muted, #64748b);

  font-size: 11px;

  line-height: 1.4;
}

.view-link{
  color: var(--theme-purple, #453D89);

  font-size: 8px;
  font-weight: 700;

  text-decoration: none;

  white-space: nowrap;
}

.view-link:hover {
  text-decoration: underline;
}

.count-badge,
.live-badge{
  padding: 5px 8px;

  border-radius: 7px;

  color: #0369a1;

  background: var(--qb-surface-soft, #F3EFF9);

  font-size: 8px;
  font-weight: 800;
}

.live-badge {
  color: #15803d;
  background: #dcfce7;
}

/* =========================================================
   ACADEMIC SNAPSHOT
========================================================= */

.academic-grid {
  display: grid;

  grid-template-columns:
    1.1fr
    0.9fr;

  gap: 13px;
}

.academic-summary-cards {
  display: grid;

  grid-template-columns:
    repeat(4, minmax(0, 1fr));

  gap: 9px;
}

.academic-mini {
  min-width: 0;

  padding: 12px;

  border-radius: 11px;
}

.academic-mini span{
  display: block;

  color: var(--qb-muted, #64748b);

  font-size: 8px;
}

.academic-mini strong {
  display: block;

  margin-top: 6px;

  color: var(--qb-text, #1E1B33);

  font-size: 19px;
}

.academic-mini small{
  display: block;

  margin-top: 3px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.blue-mini {
  background: var(--qb-surface-soft, #F8F7FC);
}

.green-mini {
  background: #f0fdf4;
}

.purple-mini {
  background: #faf5ff;
}

.orange-mini {
  background: #fff7ed;
}

/* =========================================================
   PROGRAMS
========================================================= */

.program-list {
  display: flex;
  flex-direction: column;

  gap: 11px;
}

.program-row {
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 14px;
}

.program-row-main {
  display: flex;
  align-items: center;

  gap: 9px;

  min-width: 0;
}

.program-avatar{
  width: 29px;
  height: 29px;

  flex: 0 0 29px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 9px;

  color: var(--qb-brand-violet, #6d28d9);

  background: var(--qb-surface-soft, #EDEBFA);

  font-size: 8px;
  font-weight: 800;
}

.program-row-main strong{
  display: block;

  max-width: 210px;

  overflow: hidden;

  color: var(--qb-text-soft, #334155);

  font-size: 9px;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.program-row-main span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.program-progress-wrap {
  display: flex;
  align-items: center;

  gap: 7px;

  width: 120px;
}

.program-progress {
  flex: 1;

  height: 5px;

  overflow: hidden;

  border-radius: 99px;

  background: var(--qb-surface-muted, #f1f5f9);
}

.program-progress span {
  display: block;

  height: 100%;

  border-radius: inherit;

  background:
    linear-gradient(
      90deg,
      #453D89,
      #C8499A
    );
}

.program-progress-wrap b{
  width: 27px;

  color: var(--qb-muted, #64748b);

  font-size: 7px;
  text-align: right;
}

/* =========================================================
   ANALYTICS
========================================================= */

.analytics-grid {
  display: grid;

  grid-template-columns:
    1.25fr
    0.75fr;

  gap: 13px;

  margin-top: 13px;
}

.panel-total {
  text-align: right;
}

.panel-total span{
  display: block;

  color: var(--qb-muted, #64748b);

  font-size: 10px;
  font-weight: 800;

  letter-spacing: 0.05em;
}

.panel-total strong{
  display: block;

  margin-top: 3px;

  color: var(--qb-text, #1E1B33);

  font-size: 15px;
}

.chart-panel {
  position: relative;

  min-width: 0;

  container-type: inline-size;
  container-name: adminChart;
}

.chart-panel:hover,
.chart-panel:focus-within {
  z-index: 5;
}

.chart {
  position: relative;

  display: flex;
  align-items: flex-end;

  height: 230px;

  padding:
    15px
    12px
    4px
    52px;

  overflow: visible;
}

.chart-bars {
  display: flex;
  align-items: flex-end;

  flex: 1;
  min-width: 0;

  height: 100%;
}

.chart-y{
  position: absolute;

  left: 0;
  top: 12px;
  bottom: 24px;

  display: flex;
  flex-direction: column;
  justify-content: space-between;

  color: var(--qb-muted, #64748b);

  font-size: 10px;
  font-weight: 600;
}

.chart-grid {
  position: absolute;

  left: 52px;
  right: 5px;
  top: 15px;
  bottom: 24px;

  display: flex;
  flex-direction: column;
  justify-content: space-between;

  pointer-events: none;
}

.chart-grid span {
  width: 100%;
  height: 1px;

  background: var(--qb-surface-muted, #f1f5f9);
}

.chart-item {
  position: relative;
  z-index: 2;

  flex: 1;
  min-width: 0;

  height: 100%;

  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;

  gap: 6px;
}

.bar-area {
  width: min(42px, 100%);
  height: 170px;

  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.bar {
  position: relative;

  width: 27px;
  max-width: 100%;

  min-height: 4px;

  border-radius: 7px
    7px
    3px
    3px;

  background:
    linear-gradient(
      180deg,
      #38bdf8,
      #453D89
    );

  transition:
    height 0.4s ease;
}

.bar-highlight {
  position: absolute;

  top: 0;
  left: 4px;
  right: 4px;

  height: 2px;

  border-radius: 99px;

  background: rgba(255,255,255,0.55);
}

.chart-item > span{
  max-width: 100%;

  overflow: hidden;
  text-overflow: ellipsis;

  color: var(--qb-muted, #64748b);

  font-size: 10px;
  font-weight: 600;

  white-space: nowrap;
}

.chart-tooltip{
  position: absolute;

  top: 0;
  left: 50%;

  transform: translateX(-50%);

  z-index: 6;

  max-width: 200px;

  padding: 7px 10px;

  border: 1px solid var(--qb-border, rgba(255, 255, 255, 0.12));
  border-radius: 7px;

  color: var(--qb-text, #f8fafc);

  background: var(--qb-surface, #0f172a);

  box-shadow:
    0 6px 16px
    rgba(15, 23, 42, 0.35);

  font-size: 11px;
  font-weight: 600;

  line-height: 1.45;

  text-align: center;

  pointer-events: none;

  opacity: 0;

  transition:
    opacity 0.2s ease;
}

/* Keep edge tooltips inside the card instead of
   overflowing into neighbouring panels. */

.chart-bars .chart-item:first-child .chart-tooltip {
  left: 0;
  transform: none;
}

.chart-bars .chart-item:last-child .chart-tooltip {
  left: auto;
  right: 0;
  transform: none;
}

@container adminChart (max-width: 520px) {
  .chart-tooltip {
    max-width: 150px;
  }
}

@container adminChart (max-width: 380px) {
  .chart-tooltip {
    max-width: 120px;
  }

  .chart-item > span {
    font-size: 9px;
  }
}

.chart-item:hover .chart-tooltip,
.chart-item:focus-within .chart-tooltip {
  opacity: 1;
}

.chart-empty{
  width: 100%;

  align-self: center;

  color: var(--qb-muted, #64748b);

  font-size: 12px;

  text-align: center;
}

/* ---- Attendance chart: Present / Absent series ---- */

.panel-total .attendance-totals {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  align-items: baseline;

  gap: 2px 6px;

  margin-top: 3px;

  color: var(--qb-text, #1E1B33);

  font-size: 13px;
  font-weight: 800;
}

.panel-total .attendance-totals span {
  display: inline;

  color: inherit;

  font-size: inherit;
  font-weight: inherit;

  letter-spacing: normal;

  white-space: nowrap;
}

.panel-total .attendance-totals i {
  color: var(--qb-muted, #94a3b8);

  font-style: normal;
}

.chart-legend {
  display: flex;
  align-items: center;
  flex-wrap: wrap;

  gap: 14px;

  margin: 0 0 2px 48px;
}

.legend-item {
  display: inline-flex;
  align-items: center;

  gap: 6px;

  color: var(--qb-text-soft, #475569);

  font-size: 11px;
  font-weight: 600;
}

.legend-dot {
  width: 10px;
  height: 10px;

  border-radius: 3px;
}

.legend-dot.present-dot {
  background: linear-gradient(180deg, #38bdf8, #453D89);
}

.legend-dot.absent-dot {
  background: linear-gradient(180deg, #f9a8d4, #C8499A);
}

.bar-area.dual-bar {
  gap: 5px;
}

.dual-bar .bar {
  width: 14px;
  max-width: calc(50% - 4px);
  min-height: 0;
}

.bar-present {
  background:
    linear-gradient(
      180deg,
      #38bdf8,
      #453D89
    );
}

.bar-absent {
  background:
    linear-gradient(
      180deg,
      #f9a8d4,
      #C8499A
    );
}


/* =========================================================
   ADMIN DASHBOARD — DUAL METRICS, LAYOUT, QUICK ACTIONS
========================================================= */

.stat-body.dual-metric {
  display: flex;

  gap: 12px;
}

.stat-body.dual-metric > div {
  flex: 1;

  min-width: 0;
}

.stat-body.dual-metric strong {
  font-size: 25px;
}

.stat-body strong.na-value {
  padding-top: 4px;

  color: var(--qb-muted, #94a3b8);

  font-size: 13px;
  font-weight: 700;

  letter-spacing: 0;
}

.bar-pink {
  background:
    linear-gradient(
      180deg,
      #f9a8d4,
      #C8499A
    );
}

.dashboard-layout {
  display: grid;

  grid-template-columns: minmax(0, 1fr);

  gap: 14px;

  margin-top: 14px;

  align-items: start;
}

.dashboard-main {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  gap: 14px;

  min-width: 0;
}

.quick-actions-panel {
  position: relative;

  padding: 17px;

  border: 1px solid var(--qb-border, #e2e8f0);

  border-radius: 16px;

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 7px 22px
    rgba(69, 61, 137, 0.04);
}

.quick-actions-panel h3 {
  margin: 0;

  color: var(--qb-text, #1e293b);

  font-size: 15px;
}

.quick-actions-panel > p {
  margin: 4px 0 13px;

  color: var(--qb-muted, #94a3b8);

  font-size: 12px;

  line-height: 1.5;
}

.quick-action-card {
  display: grid;

  grid-template-columns: 38px minmax(0, 1fr) auto;

  align-items: center;

  gap: 10px;

  padding: 13px;

  border: 1px solid var(--qb-border, #e2e8f0);

  border-radius: 13px;

  color: inherit;

  background: var(--qb-surface, #ffffff);

  text-decoration: none;

  margin-bottom: 0;

  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.quick-action-card:last-child {
  margin-bottom: 0;
}

.quick-action-card:hover {
  transform: translateY(-2px);

  border-color: var(--qb-border-strong, #c9bce4);

  box-shadow:
    0 8px 22px
    rgba(69, 61, 137, 0.07);
}

.quick-action-icon {
  display: flex;

  align-items: center;
  justify-content: center;

  flex: 0 0 auto;

  width: 35px;
  height: 35px;

  border-radius: 10px;

  font-size: 13px;
  font-weight: 800;
}

.quick-action-icon.application {
  color: var(--qb-brand-violet, #6d28d9);
  background: var(--qb-surface-soft, #ede9fe);
}

.quick-action-icon.teacher {
  color: #c2410c;
  background: #ffedd5;
}

.quick-action-icon.fees {
  color: #0369a1;
  background: #dbeafe;
}

.quick-action-card strong {
  display: block;

  color: var(--qb-text-soft, #334155);

  font-size: 12px;
  font-weight: 700;

  overflow-wrap: anywhere;
}

.quick-action-card span {
  display: block;

  margin-top: 3px;

  color: var(--qb-muted, #64748b);

  font-size: 10px;

  line-height: 1.4;

  overflow-wrap: anywhere;
}

.quick-action-card b {
  color: var(--qb-muted, #94a3b8);

  font-size: 13px;
}

/* =========================================================
   ADMIN DASHBOARD — CLICKABLE CARDS, FILTERS, TRI-METRICS
========================================================= */

.stat-body.tri-metric {
  display: flex;

  gap: 10px;
}

.stat-body.tri-metric > div {
  flex: 1;

  min-width: 0;
}

.stat-body.tri-metric strong {
  font-size: 21px;
}

.stat-metric-action {
  border-radius: 12px;
  cursor: pointer;
  outline: none;
  padding: 4px;
  margin: -4px;
  transition: background 0.18s ease;
}

.stat-metric-action:hover,
.stat-metric-action:focus-visible {
  background: rgba(69, 61, 137, 0.08);
}

.clickable-card {
  cursor: pointer;

  transition:
    transform 0.18s ease,
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.clickable-card:hover {
  transform: translateY(-2px);

  border-color: #c9bce4;

  box-shadow:
    0 10px 26px
    rgba(69, 61, 137, 0.1);
}

.clickable-card:focus-visible {
  outline: 2px solid var(--qb-primary, #453D89);

  outline-offset: 2px;

  box-shadow:
    0 10px 26px
    rgba(69, 61, 137, 0.12);
}

.is-updating {
  opacity: 0.55;

  pointer-events: none;

  transition: opacity 0.2s ease;
}

/* Admin date-range filter toolbar */

.admin-filter-panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-items: end;

  gap: 12px 18px;

  margin-top: 12px;

  padding: 14px 16px;

  container-name: adminFilter;

  container-type: inline-size;

  border: 1px solid var(--qb-border, #eceaf4);

  border-radius: 18px;

  background: var(--qb-surface, #ffffff);

  box-shadow: 0 8px 24px rgba(69, 61, 137, 0.08);
}

.admin-filter-panel .toolbar-header {
  align-items: baseline;
  min-width: 0;
}

.admin-filter-panel .toolbar-fields {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  align-items: end;

  gap: 10px;

  min-width: 0;

  margin-top: 0;
}

.admin-filter-panel .filter-field {
  gap: 6px;

  min-width: 0;
}

.admin-filter-panel .toolbar-actions {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: flex-end;

  gap: 8px;

  min-width: 0;

  margin-top: 0;
}

.admin-filter-panel .filter-field input,
.admin-filter-panel .filter-field select,
.admin-filter-panel .toolbar-actions button {
  height: 32px;

  box-sizing: border-box;
}

@container adminFilter (max-width: 999px) {
  .admin-filter-panel .toolbar-fields {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@container adminFilter (max-width: 639px) {
  .admin-filter-panel .toolbar-fields {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@container adminFilter (max-width: 419px) {
  .admin-filter-panel .toolbar-fields {
    grid-template-columns: minmax(0, 1fr);
  }

  .admin-filter-panel .toolbar-actions {
    width: 100%;
  }

  .admin-filter-panel .toolbar-actions button {
    flex: 1 1 0;
  }
}

.admin-filter-panel .filter-error {
  grid-column: 1 / -1;

  margin: 0;
}

.toolbar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 12px;
}

.toolbar-header h3 {
  margin: 0;

  color: var(--qb-text, #1e293b);

  font-size: 13px;
  font-weight: 800;

  line-height: 1.2;
}

.eyebrow {
  display: inline-block;
  margin-bottom: 2px;

  color: #7c3aed;

  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.filter-badge {
  padding: 3px 8px;

  border-radius: 999px;

  color: var(--qb-brand-violet, #6d28d9);
  background: #f3e8ff;

  font-size: 10px;
  font-weight: 700;
}

.toolbar-fields {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 148px));
  gap: 10px;
  margin-top: 8px;
}

.filter-field {
  display: flex;
  flex-direction: column;
  gap: 3px;

  min-width: 0;
}

.filter-field span {
  color: var(--qb-text-soft, #475569);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.filter-field input,
.filter-field select {
  width: 100%;
  min-width: 0;
  padding: 6px 8px;

  border: 1px solid var(--qb-border, #dfe7f1);
  border-radius: 8px;

  color: var(--qb-text, #1f2937);
  background: var(--qb-canvas, #f8fafc);

  font: inherit;
  font-size: 12px;
}

.filter-field input:disabled,
.filter-field select:disabled {
  opacity: 0.65;
}

.toolbar-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;

  gap: 8px;
  margin-top: 8px;
}

.primary-btn,
.secondary-btn {
  padding: 6px 12px;
  border: 0;
  border-radius: 8px;

  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
}

.primary-btn {
  color: white;
  background: linear-gradient(120deg, #453D89 0%, #C8499A 100%);
}

.secondary-btn {
  color: var(--qb-text-soft, #334155);
  background: var(--qb-surface-soft, #eef2ff);
}

.primary-btn:disabled,
.secondary-btn:disabled {
  opacity: 0.6;
  cursor: default;
}

.filter-status {
  color: var(--qb-muted, #64748b);

  font-size: 11px;
  font-weight: 600;
}

.filter-error {
  margin: 8px 0 0;

  color: #b91c1c;

  font-size: 11.5px;
  font-weight: 600;
}

/* =========================================================
   PAYMENT
========================================================= */

.payment-items {
  display: flex;
  flex-direction: column;

  gap: 9px;
}

.payment-item {
  display: grid;

  grid-template-columns:
    31px
    minmax(0, 1fr)
    auto;

  align-items: center;

  gap: 9px;

  padding: 9px;

  border: 1px solid
    #edf2f7;

  border-radius: 10px;
}

.payment-icon{
  width: 29px;
  height: 29px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 8px;

  font-size: 11px;
  font-weight: 800;
}

.payment-icon.success {
  color: #15803d;
  background: #dcfce7;
}

.payment-icon.warning {
  color: #c2410c;
  background: #ffedd5;
}

.payment-info strong{
  display: block;

  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.payment-info span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.payment-count{
  color: var(--qb-text, #1E1B33);

  font-size: 12px;
}

.collection-box {
  margin-top: 13px;

  padding: 12px;

  border-radius: 11px;

  background: var(--qb-canvas, #f8fafc);
}

.collection-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 10px;
}

.collection-heading strong{
  display: block;

  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.collection-heading span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.collection-value{
  color: var(--theme-purple, #453D89) !important;

  font-size: 14px !important;
}

.progress {
  height: 6px;

  margin-top: 9px;

  overflow: hidden;

  border-radius: 99px;

  background: var(--qb-surface-muted, #e2e8f0);
}

.progress-value {
  height: 100%;

  border-radius: inherit;

  background:
    linear-gradient(
      90deg,
      #22c55e,
      #16a34a
    );
}

.payment-summary{
  display: flex;
  align-items: center;
  justify-content: space-between;

  margin-top: 14px;

  color: var(--qb-muted, #94a3b8);

  font-size: 8px;
}

.payment-summary strong{
  color: var(--qb-text-soft, #334155);

  font-size: 10px;
}

/* =========================================================
   ACTIVITY
========================================================= */

.activity-grid {
  display: grid;

  grid-template-columns:
    1.25fr
    0.75fr;

  gap: 13px;

  margin-top: 13px;
}

.payment-table {
  display: flex;
  flex-direction: column;
}

.payment-row {
  display: grid;

  grid-template-columns:
    33px
    minmax(0, 1fr)
    90px
    90px
    auto;

  align-items: center;

  gap: 10px;

  padding: 10px 0;

  border-bottom: 1px solid
    #f1f5f9;
}

.payment-row:last-child {
  border-bottom: 0;
}

.avatar{
  width: 30px;
  height: 30px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 9px;

  color: #0369a1;

  background: var(--qb-surface-soft, #F3EFF9);

  font-size: 8px;
  font-weight: 800;
}

.payment-student {
  min-width: 0;
}

.payment-student strong{
  display: block;

  overflow: hidden;

  color: var(--qb-text-soft, #334155);

  font-size: 8px;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.payment-student span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.payment-date{
  color: var(--qb-muted, #64748b);

  font-size: 7px;
}

.payment-amount{
  color: var(--qb-text, #1E1B33);

  font-size: 9px;
  font-weight: 800;
}

.paid-pill{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 7px;
  font-weight: 800;
}

.empty{
  padding: 25px 10px;

  color: var(--qb-muted, #94a3b8);

  font-size: 9px;

  text-align: center;
}

/* =========================================================
   NOTIFICATIONS
========================================================= */

.notification-items {
  display: flex;
  flex-direction: column;

  gap: 9px;
}

.notification-item {
  display: grid;

  grid-template-columns:
    34px
    minmax(0, 1fr)
    auto;

  align-items: center;

  gap: 10px;

  padding: 10px;

  border: 1px solid
    #edf2f7;

  border-radius: 11px;
}

.notification-icon{
  width: 30px;
  height: 30px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 9px;

  font-size: 11px;
  font-weight: 800;
}

.notification-icon.email {
  color: #0369a1;
  background: var(--qb-surface-soft, #F3EFF9);
}

.notification-icon.whatsapp {
  color: #15803d;
  background: #dcfce7;
}

.notification-icon.failed {
  color: #b91c1c;
  background: #fee2e2;
}

.notification-item strong,
.notification-item span {
  display: block;
}

.notification-item strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.notification-item span{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.notification-item b{
  color: var(--qb-text, #1E1B33);

  font-size: 12px;
}

.notification-item b.danger {
  color: #dc2626;
}

.whatsapp-alert {
  display: flex;
  align-items: center;

  gap: 9px;

  margin-top: 12px;

  padding: 10px;

  border: 1px solid
    #fde68a;

  border-radius: 11px;

  background: #fffbeb;
}

.whatsapp-alert.ready {
  border-color: #bbf7d0;

  background: #f0fdf4;
}

.whatsapp-status-icon{
  color: #d97706;

  font-size: 10px;
}

.whatsapp-alert.ready .whatsapp-status-icon {
  color: #16a34a;
}

.whatsapp-alert strong,
.whatsapp-alert span {
  display: block;
}

.whatsapp-alert strong{
  color: var(--qb-text-soft, #334155);

  font-size: 8px;
}

.whatsapp-alert span{
  margin-top: 2px;

  color: var(--qb-muted, #64748b);

  font-size: 7px;
}

/* =========================================================
   ACADEMIC DATA
========================================================= */

.academic-data-grid {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  gap: 13px;

  margin-bottom: 13px;
}

.attendance-summary {
  display: grid;

  grid-template-columns:
    1.35fr
    repeat(3, 1fr);

  gap: 9px;
}

.attendance-score,
.attendance-stat {
  min-height: 82px;

  display: flex;
  flex-direction: column;
  justify-content: center;

  padding: 11px;

  border-radius: 11px;
}

.attendance-score {
  color: white;

  background:
    linear-gradient(
      135deg,
      #0f766e,
      #14b8a6
    );
}

.attendance-score strong{
  font-size: 22px;
}

.attendance-score span,
.attendance-stat span{
  margin-top: 4px;

  font-size: 7px;
  font-weight: 700;
}

.attendance-stat strong{
  font-size: 17px;
}

.attendance-stat span {
  color: var(--qb-muted, #64748b);
}

.present-stat {
  background: #f0fdf4;
}

.present-stat strong {
  color: #15803d;
}

.leave-stat {
  background: #fffbeb;
}

.leave-stat strong {
  color: #d97706;
}

.absent-stat {
  background: var(--qb-danger-soft, #fef2f2);
}

.absent-stat strong {
  color: #dc2626;
}

.attendance-progress {
  height: 7px;

  margin-top: 12px;

  overflow: hidden;

  border-radius: 99px;

  background: var(--qb-surface-muted, #e2e8f0);
}

.attendance-progress div {
  height: 100%;

  border-radius: inherit;

  background:
    linear-gradient(
      90deg,
      #14b8a6,
      #0f766e
    );

  transition:
    width 0.5s ease;
}

/* =========================================================
   COURSES
========================================================= */

.course-list {
  display: flex;
  flex-direction: column;

  gap: 8px;
}

.course-row {
  display: flex;
  align-items: center;

  gap: 9px;

  padding: 9px;

  border: 1px solid
    #edf2f7;

  border-radius: 10px;
}

.course-icon{
  width: 31px;
  height: 31px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 9px;

  color: #0369a1;

  background: var(--qb-surface-soft, #F3EFF9);

  font-size: 11px;
}

.course-info {
  flex: 1;

  min-width: 0;
}

.course-info strong,
.course-info span {
  display: block;

  overflow: hidden;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.course-info strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.course-info span{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.course-status{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 7px;
  font-weight: 800;
}

/* =========================================================
   TIMETABLE
========================================================= */

.timetable-panel {
  margin-bottom: 13px;
}

.schedule-list {
  display: flex;
  flex-direction: column;
}

.schedule-row {
  display: grid;

  grid-template-columns:
    58px
    minmax(170px, 1fr)
    110px
    minmax(160px, 0.7fr);

  align-items: center;

  gap: 13px;

  padding: 12px 0;

  border-bottom: 1px solid
    #f1f5f9;
}

.schedule-row:last-child {
  border-bottom: 0;
}

.schedule-date {
  padding: 8px;

  border-radius: 9px;

  text-align: center;

  background: #f5f3ff;
}

.schedule-date strong{
  display: block;

  color: var(--qb-brand-violet, #6d28d9);

  font-size: 14px;
}

.schedule-date span{
  display: block;

  margin-top: 2px;

  color: var(--theme-pink, #C8499A);

  font-size: 6px;
  font-weight: 800;
}

.schedule-main {
  min-width: 0;
}

.schedule-main strong,
.schedule-main span {
  display: block;

  overflow: hidden;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.schedule-main strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.schedule-main span{
  margin-top: 3px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.schedule-time strong{
  display: block;

  color: var(--theme-purple, #453D89);

  font-size: 9px;
}

.schedule-time span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.schedule-extra{
  display: flex;
  flex-direction: column;

  gap: 4px;

  color: var(--qb-muted, #64748b);

  font-size: 7px;
}

/* =========================================================
   ASSESSMENTS
========================================================= */

.assessments-panel {
  margin-bottom: 13px;
}

.assessment-list {
  display: flex;
  flex-direction: column;

  gap: 9px;
}

.assessment-card {
  display: grid;

  grid-template-columns:
    36px
    minmax(0, 1fr)
    auto;

  align-items: center;

  gap: 10px;

  padding: 11px;

  border: 1px solid
    #edf2f7;

  border-radius: 11px;
}

.assessment-icon{
  width: 31px;
  height: 31px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 9px;

  color: #c2410c;

  background: #ffedd5;

  font-size: 11px;
  font-weight: 800;
}

.assessment-main {
  min-width: 0;
}

.assessment-main strong,
.assessment-main span,
.assessment-main small {
  display: block;

  overflow: hidden;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.assessment-main strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.assessment-main span{
  margin-top: 3px;

  color: var(--qb-muted, #64748b);

  font-size: 7px;
}

.assessment-main small{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.assessment-meta {
  min-width: 150px;

  text-align: right;
}

.assessment-meta strong,
.assessment-meta span,
.assessment-meta small {
  display: block;
}

.assessment-meta strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.assessment-meta span{
  margin-top: 3px;

  color: var(--theme-purple, #453D89);

  font-size: 7px;
}

.assessment-meta small{
  margin-top: 3px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

/* =========================================================
   INSTRUCTORS
========================================================= */

.instructor-list,
.group-list {
  display: flex;
  flex-direction: column;

  gap: 8px;
}

.instructor-row,
.group-row {
  display: flex;
  align-items: center;

  gap: 9px;

  padding: 9px;

  border: 1px solid
    #edf2f7;

  border-radius: 10px;
}

.instructor-avatar{
  width: 33px;
  height: 33px;

  flex: 0 0 33px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 10px;

  color: #4338ca;

  background: var(--qb-surface-soft, #eef2ff);

  font-size: 8px;
  font-weight: 800;
}

.instructor-info,
.group-info {
  flex: 1;

  min-width: 0;
}

.instructor-info strong,
.instructor-info span,
.instructor-info small,
.group-info strong,
.group-info span,
.group-info small {
  display: block;

  overflow: hidden;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.instructor-info strong,
.group-info strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.instructor-info span,
.group-info span{
  margin-top: 2px;

  color: var(--qb-muted, #64748b);

  font-size: 7px;
}

.instructor-info small,
.group-info small{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.active-status{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 7px;
  font-weight: 800;
}

.group-icon{
  width: 33px;
  height: 33px;

  flex: 0 0 33px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 10px;

  color: #0f766e;

  background: #ccfbf1;

  font-size: 12px;
}

.group-counts {
  display: flex;
  flex-direction: column;

  gap: 3px;

  text-align: right;
}

.group-counts span{
  color: var(--qb-muted, #94a3b8);

  font-size: 6px;
}

.group-counts b{
  color: var(--qb-text-soft, #334155);

  font-size: 8px;
}

/* =========================================================
   OVERVIEW
========================================================= */

.overview-grid {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  gap: 13px;

  margin-top: 13px;
}

.student-overview {
  display: grid;

  grid-template-columns:
    1.4fr
    1fr
    1fr;

  gap: 10px;
}

.student-total,
.student-stat {
  min-height: 80px;

  display: flex;
  flex-direction: column;
  justify-content: center;

  padding: 13px;

  border-radius: 11px;
}

.student-total {
  color: white;

  background:
    linear-gradient(
      135deg,
      #453D89,
      #C8499A
    );
}

.student-total strong{
  font-size: 23px;
}

.student-total span{
  margin-top: 3px;

  color: #FCEAF4;

  font-size: 8px;
}

.student-stat {
  background: var(--qb-canvas, #f8fafc);
}

.student-stat strong {
  font-size: 19px;
}

.student-stat span{
  margin-top: 3px;

  color: var(--qb-muted, #64748b);

  font-size: 8px;
}

.student-stat.active strong {
  color: #16a34a;
}

.student-stat.disabled strong {
  color: var(--qb-muted, #64748b);
}

.service-list {
  display: flex;
  flex-direction: column;

  gap: 9px;
}

.service {
  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 8px 9px;

  border: 1px solid
    #edf2f7;

  border-radius: 9px;
}

.service-name{
  display: flex;
  align-items: center;

  gap: 7px;

  color: var(--qb-text-soft, #475569);

  font-size: 8px;
  font-weight: 600;
}

.service-dot {
  width: 6px;
  height: 6px;

  border-radius: 50%;

  background: #22c55e;
}

.service-dot.neutral {
  background: #f59e0b;
}

.service-badge{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 6px;
  font-weight: 800;
}

.service-badge.neutral {
  color: #b45309;
  background: #fef3c7;
}

/* =========================================================
   QUICK ACTIONS
========================================================= */

.quick-section {
  margin-top: 28px;
}

.quick-heading {
  margin-bottom: 12px;
}

.quick-heading h3{
  margin: 0;

  color: var(--qb-text, #1E1B33);

  font-size: 16px;
}

.quick-heading p{
  margin: 4px 0 0;

  color: var(--qb-muted, #94a3b8);

  font-size: 8px;
}

.quick-grid {
  display: grid;

  grid-template-columns:
    repeat(3, minmax(0, 1fr));

  gap: 11px;
}

.quick-card {
  display: grid;

  grid-template-columns:
    38px
    minmax(0, 1fr)
    auto;

  align-items: center;

  gap: 10px;

  padding: 13px;

  border: 1px solid
    var(--qb-border, #e2e8f0);

  border-radius: 13px;

  color: inherit;

  background: var(--qb-surface, #ffffff);

  text-decoration: none;

  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease;
}

.quick-card:hover {
  transform: translateY(-2px);

  box-shadow:
    0 8px 22px
    rgba(69, 61, 137, 0.07);
}

.quick-icon {
  width: 35px;
  height: 35px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 10px;

  font-size: 13px;
  font-weight: 800;
}

.blue-quick .quick-icon {
  color: #0369a1;
  background: var(--qb-surface-soft, #F3EFF9);
}

.green-quick .quick-icon {
  color: #15803d;
  background: #dcfce7;
}

.orange-quick .quick-icon {
  color: #c2410c;
  background: #ffedd5;
}

.quick-card strong,
.quick-card span {
  display: block;
}

.quick-card strong{
  color: var(--qb-text-soft, #334155);

  font-size: 9px;
}

.quick-card span{
  margin-top: 3px;

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

.quick-card > b {
  color: var(--qb-muted, #94a3b8);

  font-size: 13px;
}

/* =========================================================
   FOOTER
========================================================= */

.footer{
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 15px;

  margin-top: 30px;
  padding-top: 17px;

  border-top: 1px solid
    var(--qb-border, #e2e8f0);

  color: var(--qb-muted, #94a3b8);

  font-size: 7px;
}

/* =========================================================
   ANIMATION
========================================================= */

@keyframes spin {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 1200px) {

    .content {
  padding: 8px 12px 20px;
}
  .hero {
    align-items: flex-start;
    flex-direction: column;
  }

  .hero-metrics {
    width: 100%;
    justify-content: center;
  }

  .stats-grid {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }

  .academic-grid,
  .analytics-grid,
  .activity-grid {
    grid-template-columns:
      1fr;
  }

  .academic-data-grid {
    grid-template-columns:
      1fr;
  }

  .overview-grid {
    grid-template-columns:
      1fr;
  }

  .dashboard-layout {
    grid-template-columns:
      1fr;
  }

}

@media (max-width: 1024px) {

  .app-shell {
    padding-top: 0;
  }

  .content {
    padding: 8px 22px 32px;
  }

  .shared-sidebar {
    display: none;
  }

  .main {
    margin-left: 0;
    padding-top: 0;
    padding-bottom: 0;
    width: 100%;
  }

  .shared-mobile-topbar {
    position: sticky;

    top: 0;

    z-index: 500;

    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 12px 16px;

    border-bottom: 1px solid
      var(--qb-border, #e2e8f0);

    background: var(--qb-surface, #ffffff);
    backdrop-filter: blur(12px);
  }

  .mobile-brand {
    color: var(--qb-text, #1E1B33);
  }

  .mobile-brand strong {
    color: var(--qb-text, #1E1B33);
  }

  .mobile-brand span {
    color: var(--qb-muted, #64748b);
  }

  .mobile-menu-button {
    display: flex;
  }

  .mobile-backdrop {
    display: block;
  }

  .stats-grid {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }

  .academic-summary-cards {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }

  .quick-grid {
    grid-template-columns:
      1fr;
  }

  .dashboard-main {
    grid-template-columns:
      1fr;
  }

  .schedule-row {
    grid-template-columns:
      55px
      minmax(0, 1fr)
      100px;
  }

  .schedule-extra {
    display: none;
  }

}

@media (max-width: 650px) {
  .content {
    padding: 12px 12px 20px;
  }

  .top-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .top-actions {
    width: 100%;
  }

  .live-indicator {
    flex: 1;
  }

  .refresh-btn {
    flex: 0 0 auto;
  }

  .hero {
    min-height: auto;
    gap: 12px;
    padding: 18px 16px;
    border-radius: 16px;
  }

  .hero-label {
    margin-bottom: 9px;
  }

  .hero h2 {
    font-size: 22px;
    line-height: 1.2;
  }

  .hero p {
    margin: 8px 0 0;
    font-size: 11px;
    line-height: 1.5;
  }

  .hero-metrics {
    padding: 10px 7px;
  }

  .hero-metric {
    min-width: 0;
    flex: 1 1 0;
  }

  .hero-metric span {
    font-size: 7px;
  }

  .hero-metric strong {
    font-size: 15px;
  }

  .hero-divider {
    margin: 0 3px;
  }

  .stats-grid {
    grid-template-columns:
      1fr;
    gap: 10px;
    margin-top: 12px;
  }

  .stat-card {
    min-height: 0;
    padding: 14px;
    border-radius: 14px;
  }

  .stat-body {
    margin-top: 16px;
  }

  .stat-body.dual-metric {
    flex-direction: row;
    gap: 8px;
  }

  .stat-body.dual-metric > div {
    flex: 1 1 0;
  }

  .stat-body.dual-metric strong {
    font-size: 20px;
    overflow-wrap: anywhere;
  }

  .stat-body.tri-metric {
    gap: 8px;
  }

  .stat-body.tri-metric strong {
    font-size: 18px;
    overflow-wrap: anywhere;
  }

  .admin-filter-panel {
    padding: 12px;
    margin-top: 10px;
  }

  .stat-footer {
    align-items: flex-start;
    flex-wrap: wrap;
    margin-top: 10px;
    line-height: 1.4;
  }

  .dashboard-layout,
  .dashboard-main {
    gap: 10px;
  }

  .panel,
  .quick-actions-panel {
    padding: 14px;
  }

  .chart {
    height: 200px;

    padding:
      15px
      8px
      4px
      40px;
  }

  .chart-y {
    bottom: 22px;

    font-size: 9px;
  }

  .chart-grid {
    left: 40px;
    bottom: 22px;
  }

  .bar-area {
    height: 140px;
  }

  .bar {
    max-width: 100%;
  }

  .panel-header {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }

  .panel-total {
    text-align: left;
  }

  .panel-total .attendance-totals {
    justify-content: flex-start;
  }

  .chart-legend {
    margin-left: 0;
  }

  .academic-summary-cards {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }

  .attendance-summary {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }

  .attendance-score {
    grid-column:
      1 / -1;
  }

  .payment-row {
    grid-template-columns:
      33px
      minmax(0, 1fr)
      auto;
  }

  .payment-date,
  .payment-amount {
    display: none;
  }

  .schedule-row {
    grid-template-columns:
      50px
      minmax(0, 1fr);
  }

  .schedule-time {
    display: none;
  }

  .assessment-card {
    grid-template-columns:
      34px
      minmax(0, 1fr);
  }

  .assessment-meta {
    grid-column:
      2 / -1;

    min-width: 0;

    text-align: left;
  }

  .group-counts {
    display: none;
  }

  .student-overview {
    grid-template-columns:
      1fr 1fr;
  }

  .student-total {
    grid-column:
      1 / -1;
  }

  .quick-grid {
    grid-template-columns:
      1fr;
  }

  .footer {
    align-items: flex-start;
    flex-direction: column;
  }

}

@media (max-width: 420px){

  .hero-metrics {
    width: 100%;
  }

  .hero-metric {
    min-width: 0;
  }

  .hero-metric strong {
    font-size: 14px;
  }

  .academic-summary-cards {
    grid-template-columns:
      1fr;
  }

  .attendance-summary {
    grid-template-columns:
      1fr 1fr;
  }

  .attendance-score {
    grid-column:
      1 / -1;
  }

  .program-progress-wrap {
    width: 85px;
  }

  .admin-filter-panel {
    padding: 10px;
  }

}

.stat-spark {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  margin-top: 8px;
  overflow: hidden;
}

/* =========================================================
   STUDENT PORTAL
========================================================= */

.student-hero {
  position: relative;

  margin-top: 14px;

  padding: 14px 20px;

  overflow: hidden;

  border: 1px solid
    var(--qb-border, #e2e8f0);

  border-radius: 18px;

  background:
    linear-gradient(
      135deg,
      #ffffff 0%,
      #f8fafc 100%
    );

  box-shadow:
    0 8px 24px
    rgba(69, 61, 137, 0.05);
}

.student-hero-main {
  display: flex;
  align-items: center;
  gap: 18px;
}

.student-hero-text h2 {
  margin: 0;

  color: var(--qb-text, #1E1B33);

  font-size: 20px;
  font-weight: 700;
}

.student-stats .stat-card {
  min-height: 150px;
}

.student-grid {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  gap: 13px;

  margin-top: 13px;
}

.panel-link {
  color: var(--theme-purple, #453D89);

  font-size: 13px;
  font-weight: 600;

  text-decoration: none;

  white-space: nowrap;
}

.panel-link:hover {
  text-decoration: underline;
}

.panel-body {
  padding: 0 18px 18px;
}

/* Keep the dashboard on the main page scroll instead of creating a nested scrollbar. */
.scroll-body {
  max-height: none;
  overflow: visible;
  scrollbar-width: none;
  overscroll-behavior: auto;
}

.scroll-body::-webkit-scrollbar {
  width: 0;
  height: 0;
}

.student-list {
  display: flex;
  flex-direction: column;

  gap: 8px;

  margin: 0;
  padding: 0;

  list-style: none;
}

.student-list li {
  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 12px;

  padding: 10px 12px;

  border: 1px solid var(--qb-border, #eef2f7);

  border-radius: 12px;

  background: var(--qb-surface-soft, #fcfdff);
}

.student-list li > div {
  display: flex;
  flex-direction: column;

  min-width: 0;
}

.student-list strong {
  color: var(--qb-text, #1E1B33);

  font-size: 13px;
  font-weight: 600;
}

.student-list span {
  color: var(--qb-muted, #64748b);

  font-size: 13px;
}

.student-list em {
  color: var(--theme-purple, #453D89);

  font-style: normal;
  font-weight: 600;
}

.student-chip {
  padding: 3px 10px;

  border-radius: 999px;

  background: var(--qb-surface-muted, #f1f5f9);

  color: var(--qb-text-soft, #475569);

  font-size: 13px;
  font-weight: 600;

  white-space: nowrap;
}

.student-chip.chip-green {
  background: #dcfce7;
  color: #15803d;
}

.student-chip.chip-red {
  background: #fee2e2;
  color: #b91c1c;
}

.student-chip.chip-amber {
  background: #fef3c7;
  color: #b45309;
}

@media (max-width: 1100px) {
  .student-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .student-hero-main {
    align-items: flex-start;
  }

  .student-hero-text h2 {
    font-size: 16px;
  }
}

/* =========================================================
   STUDENT PROFILE CARDS
========================================================= */

.profile-wrap {
  display: grid;

  grid-template-columns:
    240px
    minmax(0, 1fr);

  gap: 0;

  margin-top: 14px;

  border: 1px solid var(--qb-border, #e2e8f0);

  border-radius: 18px;

  overflow: hidden;

  background: var(--qb-surface, #ffffff);

  box-shadow: 0 8px 24px rgba(69, 61, 137, 0.05);
}

.profile-card {
  padding: 22px;

  min-width: 0;
}

.profile-photo-card {
  display: flex;
  flex-direction: column;

  align-items: center;

  text-align: center;

  gap: 6px;

  background:
    linear-gradient(
      160deg,
      #f7f6fd 0%,
      #fdf2f9 100%
    );

  border-right: 1px solid #e9e6f5;
}

.profile-photo {
  display: flex;
  align-items: center;
  justify-content: center;

  width: 92px;
  height: 92px;

  border-radius: 50%;

  overflow: hidden;

  background: linear-gradient(135deg, #453D89, #C8499A);

  box-shadow: 0 8px 20px rgba(69, 61, 137, 0.25);

  margin-bottom: 6px;
}

.profile-photo img {
  width: 100%;
  height: 100%;

  object-fit: cover;
}

.profile-initials {
  color: #ffffff;

  font-size: 26px;
  font-weight: 700;

  letter-spacing: 0.5px;
}

.profile-name {
  margin: 0;

  color: var(--qb-text, #1E1B33);

  font-size: 16px;
  font-weight: 700;

  word-break: break-word;
}

.profile-id {
  color: var(--qb-muted, #64748b);

  font-size: 13px;
  font-weight: 600;
}

.profile-status {
  margin-top: 4px;

  padding: 3px 11px;

  border-radius: 999px;

  font-size: 13px;
  font-weight: 700;
}

.profile-status.status-on {
  color: #047857;
  background: #ecfdf5;
}

.profile-status.status-off {
  color: #b45309;
  background: #fffbeb;
}

/* ---- Right card ---- */

.profile-info-card {
  display: flex;
  flex-direction: column;
}

.profile-tabs {
  display: flex;

  gap: 4px;

  padding: 4px;

  border: 1px solid #e9e6f5;

  border-radius: 12px;

  background: #f8f7fd;

  width: fit-content;

  margin-bottom: 18px;

  overflow-x: auto;

  scrollbar-width: thin;

  -webkit-overflow-scrolling: touch;
}

.profile-tab {
  flex: 0 0 auto;

  padding: 7px 12px;

  border: 0;

  border-radius: 9px;

  background: transparent;

  color: var(--qb-muted, #64748b);

  font-size: 13px;
  font-weight: 650;

  cursor: pointer;

  transition:
    background 0.2s ease,
    color 0.2s ease;

  white-space: nowrap;
}

.profile-tab:hover {
  color: var(--qb-primary-text, #453D89);
}

.profile-tab.active {
  background: linear-gradient(135deg, #453D89, #5A4FA8);

  color: #ffffff;

  box-shadow: 0 4px 12px rgba(69, 61, 137, 0.25);
}

.profile-fields {
  display: grid;

  grid-template-columns: repeat(2, minmax(0, 1fr));

  gap: 14px 20px;
}

.field {
  display: flex;
  flex-direction: column;

  gap: 3px;

  min-width: 0;
}

.field-span {
  grid-column: 1 / -1;
}

.field-label {
  color: var(--qb-muted, #94a3b8);

  font-size: 13px;
  font-weight: 650;

  letter-spacing: 0.02em;
}

.field-value {
  color: var(--qb-text, #1E1B33);

  font-size: 13px;
  font-weight: 600;

  word-break: break-word;
}

.group-chip {
  display: inline-block;

  margin: 0 6px 4px 0;

  padding: 3px 10px;

  border-radius: 999px;

  background: var(--qb-surface-muted, #f1f5f9);

  color: var(--qb-text-soft, #475569);

  font-size: 13px;
  font-weight: 600;
}

@media (max-width: 768px) {
  .profile-wrap {
    grid-template-columns: 1fr;
  }

  .profile-photo-card {
    border-right: 0;

    border-bottom: 1px solid #e9e6f5;
  }
}

@media (max-width: 560px) {
  .profile-fields {
    grid-template-columns: 1fr;
  }

  .profile-tabs {
    width: 100%;

    overflow-x: auto;
  }
}

.app-shell {
  --desk-radius: var(--qb-radius);
  --desk-shadow: var(--qb-shadow-card);
  --desk-shadow-hover: var(--qb-shadow-hover);
  --dashboard-bg: var(--qb-canvas);
  --dashboard-surface: var(--qb-surface);
  --dashboard-text: var(--qb-text);
  --dashboard-muted: var(--qb-muted);
  --dashboard-border: var(--qb-border);
  --dashboard-border-light: var(--qb-border-light);
  --dashboard-shadow: var(--qb-shadow);
  background: var(--dashboard-bg);
  color: var(--dashboard-text);
}

</style>
<style>
html[data-theme="dark"] .dashboard-topbar,
html[data-theme="dark"] .dashboard-overview-card,
html[data-theme="dark"] .admin-filter-panel,
html[data-theme="dark"] .stat-card,
html[data-theme="dark"] .panel,
html[data-theme="dark"] .chart-panel,
html[data-theme="dark"] .quick-actions-panel,
html[data-theme="dark"] .quick-action-card,
html[data-theme="dark"] .teacher-attendance-notice,
html[data-theme="dark"] .filter-field input,
html[data-theme="dark"] .filter-field select {
  border-color: var(--qb-border-light, var(--qb-border, #262231));
}



/* Keep Fees Collected grid and plot lines subtle in dark mode. */
html[data-theme="dark"] .fees-collected-panel .apexcharts-gridline,
html[data-theme="dark"] .fees-collected-panel .apexcharts-xaxis-tick,
html[data-theme="dark"] .fees-collected-panel .apexcharts-grid-borders line {
  stroke: var(--qb-border-light, var(--qb-border, #262231)) !important;
  stroke-opacity: 0.35 !important;
}

html[data-theme="dark"] .fees-collected-panel .apexcharts-line {
  stroke-opacity: 0.72 !important;
}

html[data-theme="dark"] .fees-collected-panel .apexcharts-marker {
  stroke: var(--qb-border-light, var(--qb-border, #262231)) !important;
  stroke-opacity: 0.45 !important;
}
</style>
