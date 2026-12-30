<template>
  <div class="student-dashboard">
    <div class="student-main-content">
      <section v-if="isStudent" class="mobile-dashboard-greeting">
        <p class="mobile-dashboard-greeting-line">{{ greeting }}, {{ studentDisplayName }} 👋</p>
        <p class="mobile-dashboard-greeting-meta">{{ todayLabel }}<span v-if="todayClassLabel"> · {{ todayClassLabel }}</span></p>
      </section>
<section class="student-hero" :class="{ 'bell-open': notificationsOpen }">

          <div class="student-hero-main">

            <PortalMenuButton />

            <div class="student-hero-text">

              <h2>
                {{ greeting }}, {{ studentDisplayName }}
              </h2>

            </div>

            <div class="student-header-actions">
              <div class="bell-wrap" ref="bellWrap">

              <button
                type="button"
                class="bell-button"
                aria-label="Notifications"
                :aria-expanded="notificationsOpen"
                @click.stop="toggleNotifications"
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" stroke-linecap="round" stroke-linejoin="round" />
                  <path d="M13.7 21a2 2 0 0 1-3.4 0" stroke-linecap="round" stroke-linejoin="round" />
                </svg>

                <span
                  v-if="notificationUnread"
                  class="bell-badge"
                >
                  {{ notificationUnread > 99 ? '99+' : notificationUnread }}
                </span>
              </button>

              <Teleport to="body">
                <div
                  v-if="notificationsOpen"
                  ref="bellPanelRef"
                  class="bell-panel"
                  role="dialog"
                  aria-label="Notifications"
                  @click.stop
                >

                <div class="bell-panel-head">

                  <strong>Notifications</strong>

                  <button
                    type="button"
                    class="bell-close"
                    aria-label="Close notifications"
                    @click="closeNotifications"
                  >
                    ×
                  </button>

                </div>

                <div class="bell-panel-meta">

                  <span v-if="notificationUnread">{{ notificationUnread }} unread</span>
                  <span v-else>All caught up</span>

                  <button
                    v-if="notificationUnread"
                    type="button"
                    :disabled="markingAllFromBell"
                    @click="markAllFromBell"
                  >
                    {{ markingAllFromBell ? 'Updating…' : 'Mark all read' }}
                  </button>

                </div>

                <div class="bell-panel-list">

                  <div
                    v-if="notificationsLoading && !notifications.length"
                    class="bell-state"
                    role="status"
                  >
                    Loading notifications…
                  </div>

                  <div
                    v-else-if="notificationsError"
                    class="bell-state bell-state-error"
                    role="alert"
                  >
                    <p>{{ notificationsError }}</p>
                    <button type="button" @click="loadNotifications">Try again</button>
                  </div>

                  <div
                    v-else-if="!notifications.length"
                    class="bell-state"
                  >
                    You're all caught up.
                  </div>

                  <template v-else>
                    <article
                      v-for="notification in notifications"
                      :key="notification.name"
                      class="bell-item"
                      :class="{ unread: !notification.read }"
                    >
                    <span
                      class="bell-dot"
                      :class="{ show: !notification.read }"
                      aria-hidden="true"
                    ></span>

                    <div class="bell-item-body">

                      <p class="bell-item-title">{{ notification.title }}</p>

                      <p class="bell-item-desc">{{ notification.description }}</p>

                      <div class="bell-item-meta">

                        <time :datetime="notification.creation">
                          {{ formatNotificationTime(notification.creation) }}
                        </time>

                        <button
                          v-if="!notification.read"
                          type="button"
                          :disabled="bellBusy === notification.name"
                          @click="markNotificationReadFromBell(notification)"
                        >
                          {{ bellBusy === notification.name ? 'Saving…' : 'Mark read' }}
                        </button>

                      </div>

                    </div>

                  </article>
                  </template>

                </div>

                <router-link
                  to="/student-notifications"
                  class="bell-view-all"
                  @click="closeNotifications"
                >
                  View all notifications
                </router-link>

              </div>
              </Teleport>

            </div>

              <PortalAvatarMenu
                class="desktop-dashboard-avatar"
                :name="studentDisplayName"
                :photo="profilePhoto"
                account-label="Student Account"
              />

          </div>

          </div>

          <div v-if="!studentProfile.name" class="empty">
            No student record is linked to this account yet.
            Contact your administrator.
          </div>

        </section>

        <!-- =================================================
             STUDENT PROFILE CARDS
             Two connected cards: photo + tabbed information.
        ================================================== -->
        <section
          v-if="studentProfile.name"
          class="profile-wrap"
        >

          <!-- Left card: photo + identity -->
          <article class="profile-card profile-photo-card">

            <div class="profile-photo">
              <img
                v-if="profilePhoto"
                :src="profilePhoto"
                :alt="studentDisplayName"
                @error="profilePhotoBroken = true"
              />

              <span v-else class="profile-initials">
                {{ studentInitials }}
              </span>
            </div>

            <h3 class="profile-name">
              {{ studentDisplayName }}
            </h3>

            <span class="profile-id">
              {{ studentProfile.name }}
            </span>

            <span
              class="profile-status"
              :class="studentProfile.enabled ? 'status-on' : 'status-off'"
            >
              {{ studentProfile.enabled ? 'Active' : 'Inactive' }}
            </span>

          </article>

          <!-- Right card: tabbed student information -->
          <article class="profile-card profile-info-card">

            <div class="profile-tabs">
              <button
                v-for="tab in profileTabs"
                :key="tab"
                type="button"
                class="profile-tab"
                :class="{ active: activeProfileTab === tab }"
                @click="activeProfileTab = tab"
              >
                {{ tab }}
              </button>
            </div>

            <div class="profile-fields">

              <!-- ===========================================
                   PERSONAL
              ============================================ -->
              <template v-if="activeProfileTab === 'Personal'">

                <div class="field">
                  <span class="field-label">Student ID</span>
                  <span class="field-value">
                    {{ studentProfile.name || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Full Name</span>
                  <span class="field-value">
                    {{ profileFullName || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Date of Birth</span>
                  <span class="field-value">
                    {{ formatDateField(studentProfile.date_of_birth) }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Gender</span>
                  <span class="field-value">
                    {{ studentProfile.gender || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Nationality</span>
                  <span class="field-value">
                    {{ studentProfile.nationality || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Blood Group</span>
                  <span class="field-value">
                    {{ studentProfile.blood_group || 'Not provided' }}
                  </span>
                </div>

              </template>

              <!-- ===========================================
                   CONTACT
              ============================================ -->
              <template v-else-if="activeProfileTab === 'Contact'">

                <div class="field">
                  <span class="field-label">Student Email</span>
                  <span class="field-value">
                    {{ studentProfile.student_email_id || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Mobile Number</span>
                  <span class="field-value">
                    {{ studentProfile.student_mobile_number || 'Not provided' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Guardian Name</span>
                  <span class="field-value">
                    {{ primaryGuardian.name || 'Not assigned' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Guardian Contact</span>
                  <span class="field-value">
                    {{ primaryGuardian.mobile || primaryGuardian.email || 'Not provided' }}
                  </span>
                </div>

                <div class="field field-span">
                  <span class="field-label">Address</span>
                  <span class="field-value">
                    {{ profileAddress || 'Not provided' }}
                  </span>
                </div>

              </template>

              <!-- ===========================================
                   ACADEMIC
              ============================================ -->
              <template v-else>

                <div class="field">
                  <span class="field-label">Program</span>
                  <span class="field-value">
                    {{ studentProfile.program || 'Not assigned' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Academic Year</span>
                  <span class="field-value">
                    {{ studentProfile.academic_year || 'Not assigned' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Academic Term</span>
                  <span class="field-value">
                    {{ studentProfile.academic_term || 'Not assigned' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Batch</span>
                  <span class="field-value">
                    {{ studentProfile.batch || 'Not assigned' }}
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Student Group{{ profileGroups.length === 1 ? '' : 's' }}</span>
                  <span class="field-value">
                    <template v-if="profileGroups.length">
                      <span
                        v-for="group in profileGroups"
                        :key="group"
                        class="group-chip"
                      >
                        {{ group }}
                      </span>
                    </template>
                    <template v-else>Not assigned</template>
                  </span>
                </div>

                <div class="field">
                  <span class="field-label">Enrollment Status</span>
                  <span class="field-value">
                    {{ studentProfile.program ? 'Enrolled' : 'Not enrolled' }}
                  </span>
                </div>

              </template>

            </div>

          </article>

        </section>

        <section
          v-if="studentProfile.name"
          class="stats-grid student-stats"
        >

          <article
            class="stat-card is-clickable"
            role="button"
            tabindex="0"
            @click="goTo('/attendance')"
            @keyup.enter="goTo('/attendance')"
          >

            <div class="stat-card-top">
              <div class="stat-icon blue">
                ◉
              </div>

              <span class="stat-tag">
                ATTENDANCE
              </span>
            </div>

            <div class="stat-body">
              <span>
                My Attendance
              </span>

              <strong>
                {{ studentAttendance.attendance_percentage || 0 }}%
              </strong>
            </div>

            <div v-if="studentTrends.attendance && studentTrends.attendance.length" class="stat-spark">
              <Sparkline
                :values="studentTrends.attendance"
                :aria-label="'Cumulative attendance percentage trend'"
                :width="120"
                :height="32"
              />
            </div>

            <div class="stat-footer">
              {{ studentAttendance.present || 0 }} present ·
              {{ studentAttendance.absent || 0 }} absent ·
              {{ studentAttendance.leave || 0 }} leave
            </div>

          </article>

          <article
            class="stat-card green-card is-clickable"
            role="button"
            tabindex="0"
            @click="goTo('/fees')"
            @keyup.enter="goTo('/fees')"
          >

            <div class="stat-card-top">
              <div class="stat-icon green">
                ₹
              </div>

              <span class="stat-tag green-tag">
                FEES
              </span>
            </div>

            <div class="stat-body">
              <span>
                Outstanding Fees
              </span>

              <strong>
                {{ formatCurrency(studentFees.total_outstanding) }}
              </strong>
            </div>

            <div class="stat-footer">
              {{ studentFees.unpaid_invoices || 0 }} unpaid ·
              {{ studentFees.paid_invoices || 0 }} paid
            </div>

          </article>

          <article
            class="stat-card orange-card is-clickable"
            role="button"
            tabindex="0"
            @click="goTo('/timetable')"
            @keyup.enter="goTo('/timetable')"
          >

            <div class="stat-card-top">
              <div class="stat-icon orange">
                ⏳
              </div>

              <span class="stat-tag orange-tag">
                TIMETABLE
              </span>
            </div>

            <div class="stat-body">
              <span>
                Today's Classes
              </span>

              <strong>
                {{ studentToday.length }}
              </strong>
            </div>

            <div class="stat-footer">
              {{ studentToday.length ? 'Next: ' + nextClassLabel : 'No classes today' }}
            </div>

          </article>

          <article
            class="stat-card purple-card is-clickable"
            role="button"
            tabindex="0"
            @click="goTo('/attendance')"
            @keyup.enter="goTo('/attendance')"
          >

            <div class="stat-card-top">
              <div class="stat-icon purple">
                ✉
              </div>

              <span class="stat-tag purple-tag">
                LEAVE
              </span>
            </div>

            <div class="stat-body">
              <span>
                Leave Requests
              </span>

              <strong>
                {{ pendingLeaveCount }}
              </strong>
            </div>

            <div class="stat-footer">
              {{ pendingLeaveCount }} awaiting approval
            </div>

          </article>

        </section>

        <div v-if="studentProfile.name" class="student-grid">

          <section class="panel">

            <div class="panel-header">

              <div class="panel-title">

                <div class="panel-icon blue">
                  🗓
                </div>

                <div>
                  <h3>
                    Today's Classes
                  </h3>

                  <p>
                    Sessions scheduled for today
                  </p>
                </div>

              </div>

              <router-link
                to="/timetable"
                class="panel-link"
              >
                Open timetable →
              </router-link>

            </div>

            <div class="panel-body scroll-body">
              <ul
                v-if="studentToday.length"
                class="student-list"
              >
                <li
                  v-for="session in studentToday"
                  :key="session.id"
                >
                  <div>
                    <strong>
                      {{ session.course || 'Class' }}
                    </strong>

                    <span>
                      {{ session.fromTime }}
                      – {{ session.toTime }}
                    </span>
                  </div>

                  <span class="student-chip">
                    {{ session.studentGroup }}
                  </span>
                </li>
              </ul>

              <div v-else class="empty">
                No classes scheduled today.
              </div>
            </div>

          </section>

          <section class="panel">

            <div class="panel-header">

              <div class="panel-title">

                <div class="panel-icon green">
                  ✓
                </div>

                <div>
                  <h3>
                    Recent Attendance
                  </h3>

                  <p>
                    Your latest marked sessions
                  </p>
                </div>

              </div>

              <router-link
                to="/attendance"
                class="panel-link"
              >
                Open attendance →
              </router-link>

            </div>

            <div class="panel-body scroll-body">
              <ul
                v-if="studentAttendance.recent?.length"
                class="student-list"
              >
                <li
                  v-for="row in studentAttendance.recent"
                  :key="row.id"
                >
                  <div>
                    <strong>
                      {{ formatDate(row.date) }}
                    </strong>

                    <span>
                      {{ row.group || 'Attendance' }}
                    </span>
                  </div>

                  <span
                    class="student-chip"
                    :class="statusClass(row.status)"
                  >
                    {{ row.status }}
                  </span>
                </li>
              </ul>

              <div v-else class="empty">
                No attendance marked yet.
              </div>
            </div>

          </section>

          <section class="panel">

            <div class="panel-header">

              <div class="panel-title">

                <div class="panel-icon indigo">
                  ₹
                </div>

                <div>
                  <h3>
                    My Fees
                  </h3>

                  <p>
                    Invoices issued to you
                  </p>
                </div>

              </div>

              <router-link
                to="/fees"
                class="panel-link"
              >
                Open fees →
              </router-link>

            </div>

            <div class="panel-body scroll-body">
              <ul
                v-if="studentFeesRows.length"
                class="student-list"
              >
                <li
                  v-for="row in studentFeesRows"
                  :key="row.invoice"
                >
                  <div>
                    <strong>
                      {{ row.invoice }}
                    </strong>

                    <span>
                      {{ row.feeType }} ·
                      {{ formatDate(row.date) }}
                    </span>
                  </div>

                  <span
                    class="student-chip"
                    :class="statusClass(row.status)"
                  >
                    {{ formatCurrency(row.outstandingAmount) }} ·
                    {{ row.status }}
                  </span>
                </li>
              </ul>

              <div v-else class="empty">
                No fee invoices for your account.
              </div>
            </div>

          </section>

          <section class="panel">

            <div class="panel-header">

              <div class="panel-title">

                <div class="panel-icon orange">
                  ✉
                </div>

                <div>
                  <h3>
                    My Leave Applications
                  </h3>

                  <p>
                    Raise and track time off
                  </p>
                </div>

              </div>

              <router-link
                to="/attendance"
                class="panel-link"
              >
                Apply for leave →
              </router-link>

            </div>

            <div class="panel-body scroll-body">
              <ul
                v-if="studentLeaveRows.length"
                class="student-list"
              >
                <li
                  v-for="row in studentLeaveRows"
                  :key="row.id || row.name"
                >
                  <div>
                    <strong>
                      {{ formatDate(row.from_date || row.date) }}
                      – {{ formatDate(row.to_date) }}
                    </strong>

                    <span>
                      {{ row.reason || 'Leave request' }}
                    </span>
                  </div>

                  <span
                    class="student-chip"
                    :class="statusClass(row.status)"
                  >
                    {{ row.status }}
                  </span>
                </li>
              </ul>

              <div v-else class="empty">
                No leave applications yet.
              </div>
            </div>

          </section>

          <section class="panel holiday-panel">

            <div class="panel-header">

              <div class="panel-title">

                <div class="panel-icon pink">
                  ✦
                </div>

                <div>
                  <h3>
                    Upcoming Holidays
                  </h3>

                  <p>
                    Holidays from your institution's list
                  </p>
                </div>

              </div>

            </div>

            <div class="panel-body scroll-body">
              <ul
                v-if="!holidaysLoading && upcomingHolidays.length"
                class="student-list"
              >
                <li
                  v-for="holiday in upcomingHolidays"
                  :key="holiday.date + '|' + holiday.name"
                >
                  <div>
                    <strong>
                      {{ holiday.name }}
                    </strong>

                    <span>
                      {{ formatDate(holiday.date) }}<template
                        v-if="holidayTypeLabel(holiday)"
                      >
                        · {{ holidayTypeLabel(holiday) }}
                      </template>
                    </span>
                  </div>
                </li>
              </ul>

              <div v-else class="empty">
                {{ holidaysLoading ? 'Loading upcoming holidays…' : 'No holidays in the next month' }}
              </div>
            </div>

          </section>

        </div>

    </div>
  </div>
</template>

<script>
import { getContext, isInstructorUser, isStaffUser, isStudentUser } from '@/lib/context'
import { apiGet, apiPost } from '@/lib/api'
import Sparkline from '@/components/Sparkline.vue'
import PortalMenuButton from '@/components/PortalMenuButton.vue'
import PortalAvatarMenu from '@/components/PortalAvatarMenu.vue'

export default {
  name: 'StudentDashboard',

  components: {
    Sparkline,
    PortalMenuButton,
    PortalAvatarMenu,
  },

  data() {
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
          present_today: 0,
          attendance_date: '',
        },

        teachers: {
          total: 0,
          present_today: null,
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
          recorded_days: 0,
          available: false,
        },

        charts: {
          fees_collected: [],
          attendance: [],
        },
      },

      profileTabs: ['Personal', 'Contact', 'Academic'],

      activeProfileTab: 'Personal',

      profilePhotoBroken: false,

      notificationsOpen: false,

      notifications: [],

      notificationsLoading: false,

      upcomingHolidays: [],

      holidaysLoading: true,

      notificationsError: '',

      notificationUnread: 0,

      bellBusy: '',

      markingAllFromBell: false,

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

    studentTrends() {
      return this.studentDashboard?.trends || {}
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

    studentToday() {
      const rows = this.studentDashboard?.timetable

      return Array.isArray(rows)
        ? rows.filter(session => session.isToday).slice(0, 8)
        : []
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

    attendanceChartAxis() {
      return ['100%', '75%', '50%', '25%', '0']
    },

    hasAttendanceChartData() {
      const series = this.adminStats?.charts?.attendance || []

      return series.some(
        month => Number(month.percentage) > 0
      )
    },

    todayLabel() {
      try {
        return new Date().toLocaleDateString(undefined, {
          weekday: 'long',
          month: 'long',
          day: 'numeric',
        })
      } catch (e) {
        return ''
      }
    },

    todayClassLabel() {
      const rows = this.studentToday || []
      if (rows.length) {
        const first = rows[0] || {}
        return first.course || first.student_group || first.program || (rows.length + ' class' + (rows.length === 1 ? '' : 'es') + ' today')
      }
      return this.studentProfile && (this.studentProfile.student_group || this.studentProfile.program || this.studentProfile.batch || '')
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
  this.loadDashboard()
  this.loadNotifications()
  this.loadUpcomingHolidays()
  window.addEventListener('student-notifications-updated', this.loadNotifications)
  this._bellOutsideHandler = (event) => {
    if (!this.notificationsOpen) return
    const wrap = this.$refs.bellWrap
    if (wrap && !wrap.contains(event.target)) {
      this.closeNotifications()
    }
  }
  document.addEventListener('click', this._bellOutsideHandler)
  this._bellKeyHandler = (event) => {
    if (event.key === 'Escape' && this.notificationsOpen) {
      this.closeNotifications()
    }
  }
  document.addEventListener('keydown', this._bellKeyHandler)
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
  window.removeEventListener('student-notifications-updated', this.loadNotifications)
  if (this._bellOutsideHandler) {
    document.removeEventListener('click', this._bellOutsideHandler)
  }
  if (this._bellKeyHandler) {
    document.removeEventListener('keydown', this._bellKeyHandler)
  }
},

  methods: {

goTo(path) {
  if (this.$route?.path !== path) {
    this.$router.push(path).catch(() => {})
  }
},

async loadNotifications() {
  this.notificationsLoading = true
  this.notificationsError = ''

  try {
    const result = await apiGet(
      '/api/method/frontend_custom_app.api.student_notifications.get_student_notifications',
      { limit: 20 }
    )
    this.notifications = Array.isArray(result?.notifications)
      ? result.notifications
      : []
    this.notificationUnread = Number(result?.unread_count) || 0
  } catch (requestError) {
    this.notificationsError = requestError.message || 'Please try again.'
  } finally {
    this.notificationsLoading = false
  }
},

toggleNotifications() {
  if (this.notificationsOpen) {
    this.closeNotifications()
    return
  }

  this.notificationsOpen = true
  this.loadNotifications()
  this.$nextTick(function() {
    var vm = this
    vm.positionBellPanel()
  })
},

closeNotifications() {
  this.notificationsOpen = false
},

positionBellPanel() {
  var wrap = this.$refs.bellWrap
  var panel = this.$refs.bellPanelRef
  if (!wrap || !panel) {
    return
  }
  var rect = wrap.getBoundingClientRect()
  var panelWidth = panel.offsetWidth
  var top = rect.bottom + window.pageYOffset + 10
  var left = rect.right + window.pageXOffset - panelWidth
  var minLeft = window.pageXOffset + 10
  var maxLeft = window.pageXOffset + window.innerWidth - 10 - panelWidth
  if (left < minLeft) {
    left = minLeft
  }
  if (left > maxLeft) {
    left = maxLeft
  }
  panel.style.top = top + 'px'
  panel.style.left = left + 'px'
},

async markNotificationReadFromBell(notification) {
  if (this.bellBusy) return

  this.bellBusy = notification.name

  try {
    await apiPost(
      '/api/method/frontend_custom_app.api.student_notifications.mark_student_notification_read',
      { notification_name: notification.name }
    )
    notification.read = true
    this.notificationUnread = Math.max(0, this.notificationUnread - 1)
    window.dispatchEvent(new Event('student-notifications-updated'))
  } catch (requestError) {
    this.notificationsError = requestError.message || 'Unable to update this notification.'
  } finally {
    this.bellBusy = ''
  }
},

async markAllFromBell() {
  if (this.markingAllFromBell || !this.notificationUnread) return

  this.markingAllFromBell = true

  try {
    await apiPost(
      '/api/method/frontend_custom_app.api.student_notifications.mark_all_student_notifications_read'
    )
    this.notifications.forEach(notification => {
      notification.read = true
    })
    this.notificationUnread = 0
    window.dispatchEvent(new Event('student-notifications-updated'))
  } catch (requestError) {
    this.notificationsError = requestError.message || 'Unable to update notifications.'
  } finally {
    this.markingAllFromBell = false
  }
},

formatNotificationTime(value) {
  if (!value) return ''
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
},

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

    async loadUpcomingHolidays() {
      this.holidaysLoading = true

      try {
        const year = new Date().getFullYear()

        const requestYear = (targetYear) =>
          this.fetchJson(
            '/api/method/frontend_custom_app.api.holidays.get_holidays' +
            `?payload=${encodeURIComponent(JSON.stringify({ year: targetYear }))}`
          )

        const [currentResult, nextResult] = await Promise.all([
          requestYear(year),
          requestYear(year + 1),
        ])

        const rows = [
          ...(currentResult?.message?.holidays || []),
          ...(nextResult?.message?.holidays || []),
        ]

        const startOfToday = new Date()
        startOfToday.setHours(0, 0, 0, 0)

        const oneMonthAhead = new Date(startOfToday)
        oneMonthAhead.setMonth(oneMonthAhead.getMonth() + 1)
        oneMonthAhead.setHours(23, 59, 59, 999)

        const seen = new Set()

        this.upcomingHolidays = rows
          .filter((row) => {
            if (!row?.date) {
              return false
            }

            const parts = String(row.date).split('-')
            const parsed = new Date(
              Number(parts[0]),
              Number(parts[1] || 1) - 1,
              Number(parts[2] || 1)
            )

            if (
              Number.isNaN(parsed.getTime()) ||
              parsed.getTime() < startOfToday.getTime() ||
              parsed.getTime() > oneMonthAhead.getTime()
            ) {
              return false
            }

            const key = `${row.date}|${row.name}`

            if (seen.has(key)) {
              return false
            }

            seen.add(key)
            return true
          })
          .sort((a, b) => String(a.date).localeCompare(String(b.date)))
      } catch (requestError) {
        console.warn('Upcoming holidays error:', requestError)
        this.upcomingHolidays = []
      } finally {
        this.holidaysLoading = false
      }
    },

    holidayTypeLabel(holiday) {
      const type = String(holiday?.type || '').toLowerCase()

      if (type === 'gazetted') {
        return 'Gazetted holiday'
      }

      if (type === 'restricted') {
        return 'Restricted holiday'
      }

      return ''
    },

    async loadDashboard() {
      this.loading = true
      this.error = null

      try {

        this.context = await getContext()

        /* ---------------------------------------------
           ADMIN: aggregate stats from the backend
        --------------------------------------------- */

        if (isStaffUser(this.context)) {

          const adminResult = await this.fetchJson(
            '/api/method/frontend_custom_app.api.dashboard.get_admin_dashboard'
          )

          this.adminStats = this.normalizeAdminStats(
            adminResult?.message
          )

          this.dashboard = {
            ...this.dashboard,
            mode: 'staff',
          }

          return
        }

        /* ---------------------------------------------
           INSTRUCTOR / STUDENT
        --------------------------------------------- */

        const dashboardResult = await this.fetchJson(
          '/api/method/frontend_custom_app.api.education.get_dashboard'
        )

        if (dashboardResult?.message) {

          const message =
            dashboardResult.message

          if (message.mode === 'student') {

            this.studentDashboard = message
            var profile = (message && message.profile) || {}
            var name = profile.student_name || this.context?.full_name || 'Student'
            var photo = profile.image || profile.student_image || ''
            window.dispatchEvent(
              new CustomEvent('student-display-name', {
                detail: { name: name, photo: photo },
              })
            )
            window.dispatchEvent(
              new CustomEvent('student-profile-updated', {
                detail: { name: name, photo: photo },
              })
            )

          }

          this.dashboard = {
            ...this.dashboard,
            ...message,
          }
        }

      } catch (error) {

        console.error(
          'Dashboard API error:',
          error
        )

        this.error =
          error?.message ||
          'Unable to load dashboard data.'

      } finally {

        this.loading = false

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

          present_today:
            Number(data.students?.present_today) || 0,

          attendance_date:
            data.students?.attendance_date || '',
        },

        teachers: {
          total: Number(data.teachers?.total) || 0,

          present_today:
            data.teachers?.present_today ?? null,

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

          recorded_days:
            Number(data.attendance?.recorded_days) || 0,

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

    getAttendanceBarHeight(percentage) {
      const value = Number(percentage)

      if (!Number.isFinite(value) || value <= 0) {
        return 3
      }

      return Math.max(
        Math.min(Math.round(value), 100),
        5
      )
    },

    attendanceTooltip(month) {
      if (
        month.percentage === null ||
        month.percentage === undefined
      ) {
        return `${month.label}: No records`
      }

      return (
        `${month.label}: ${month.percentage}% ` +
        `(${month.present_days}/${month.recorded_days} student-days)`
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
  margin-left: 255px;
  width: calc(100% - 255px);
  max-width: calc(100% - 255px);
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
  margin-left: 255px;
  width: calc(100% - 255px);
  max-width: calc(100% - 255px);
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

  background: linear-gradient(135deg, #3f3880, #5b52a8);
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
/* =========================================================
   HERO
========================================================= */

.hero {
  position: relative;

  display: flex;
  align-items: center;
  justify-content: space-between;

  gap: 30px;

  min-height: 160px;
padding: 24px 32px;

  overflow: hidden;

  border-radius: 22px;

  color: white;

  background: linear-gradient(
  120deg,
  #453D89 0%,
  #75449A 52%,
  #C8499A 100%
);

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

  color: #cbd5e1;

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

  font-size: 10px;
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

.stat-card.is-clickable {
  cursor: pointer;

  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.stat-card.is-clickable:hover {
  transform: translateY(-2px);

  border-color: #c9c4e4;

  box-shadow:
    0 10px 26px
    rgba(69, 61, 137, 0.12);
}

.stat-card.is-clickable:focus-visible {
  outline: 2px solid var(--qb-primary, #453D89);
  outline-offset: 2px;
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

  letter-spacing: 0.04em;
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

  color: var(--qb-muted, #64748b);

  font-size: 12px;
}

.stat-body strong{
  display: block;

  margin-top: 5px;

  color: var(--qb-text, #1E1B33);

  font-size: 25px;
  font-weight: 800;

  letter-spacing: -0.04em;
}

.stat-footer{
  position: relative;
  z-index: 2;

  display: flex;
  align-items: center;

  gap: 6px;

  margin-top: 14px;

  color: var(--qb-muted, #64748b);

  font-size: 11px;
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

  font-size: 10px;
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
}

.panel-title p{
  margin: 3px 0 0;

  color: var(--qb-muted, #64748b);

  font-size: 11px;
}

.view-link{
  color: var(--theme-purple, #453D89);

  font-size: 12px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
  font-weight: 800;
}

.panel-total strong{
  display: block;

  margin-top: 3px;

  color: var(--qb-text, #1E1B33);

  font-size: 14px;
}

.chart {
  position: relative;

  display: flex;
  align-items: flex-end;

  height: 190px;

  padding:
    15px
    12px
    4px
    38px;

  overflow: hidden;
}

.chart-y{
  position: absolute;

  left: 0;
  top: 12px;
  bottom: 22px;

  display: flex;
  flex-direction: column;
  justify-content: space-between;

  color: #cbd5e1;

  font-size: 6px;
}

.chart-grid {
  position: absolute;

  left: 38px;
  right: 5px;
  top: 15px;
  bottom: 23px;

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

  height: 100%;

  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;

  gap: 6px;
}

.bar-area {
  width: 42px;
  height: 135px;

  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.bar {
  position: relative;

  width: 27px;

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
  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
}

.chart-tooltip{
  position: absolute;

  top: 0;

  padding: 4px 5px;

  border-radius: 5px;

  color: var(--qb-text-soft, #475569);

  background: var(--qb-canvas, #f8fafc);

  font-size: 6px;

  opacity: 0;

  transition:
    opacity 0.2s ease;
}

.chart-item:hover .chart-tooltip {
  opacity: 1;
}

.chart-empty{
  width: 100%;

  align-self: center;

  color: var(--qb-muted, #94a3b8);

  font-size: 9px;

  text-align: center;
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

  grid-template-columns:
    minmax(0, 1fr)
    300px;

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
  display: flex;

  align-items: center;

  gap: 11px;

  padding: 11px 12px;

  border: 1px solid #edf2f7;

  border-radius: 12px;

  background: var(--qb-surface, #ffffff);

  text-decoration: none;

  margin-bottom: 9px;

  transition:
    transform 0.15s ease,
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.quick-action-card:last-child {
  margin-bottom: 0;
}

.quick-action-card:hover {
  transform: translateY(-1px);

  border-color: #c9bce4;

  box-shadow:
    0 6px 16px
    rgba(69, 61, 137, 0.08);
}

.quick-action-icon {
  display: flex;

  align-items: center;
  justify-content: center;

  flex: 0 0 auto;

  width: 34px;
  height: 34px;

  border-radius: 10px;

  color: #ffffff;

  font-size: 13px;
  font-weight: 700;
}

.quick-action-icon.application {
  background: linear-gradient(105deg, #453D89, #7c6fd6);
}

.quick-action-icon.teacher {
  background: linear-gradient(105deg, #7c6fd6, #C8499A);
}

.quick-action-icon.fees {
  background: linear-gradient(105deg, #C8499A, #f472b6);
}

.quick-action-card strong {
  display: block;

  color: var(--qb-text, #1e293b);

  font-size: 13px;
}

.quick-action-card span {
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 12px;

  line-height: 1.4;
}

.quick-action-card b {
  margin-left: auto;

  color: var(--qb-primary-text, #453D89);

  font-size: 13px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
  font-weight: 800;
}

.payment-student {
  min-width: 0;
}

.payment-student strong{
  display: block;

  overflow: hidden;

  color: var(--qb-text-soft, #334155);

  font-size: 10px;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.payment-student span{
  display: block;

  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
}

.payment-date{
  color: var(--qb-muted, #64748b);

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
}

.whatsapp-alert span{
  margin-top: 2px;

  color: var(--qb-muted, #64748b);

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
}

.course-status{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
}

.schedule-extra{
  display: flex;
  flex-direction: column;

  gap: 4px;

  color: var(--qb-muted, #64748b);

  font-size: 10px;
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

  font-size: 10px;
}

.assessment-main small{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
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

  font-size: 10px;
}

.assessment-meta small{
  margin-top: 3px;

  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
}

.instructor-info small,
.group-info small{
  margin-top: 2px;

  color: var(--qb-muted, #94a3b8);

  font-size: 10px;
}

.active-status{
  padding: 4px 6px;

  border-radius: 6px;

  color: #15803d;

  background: #dcfce7;

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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

  font-size: 10px;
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
  padding: 24px 22px 35px;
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

  .shared-sidebar {
    display: none;
  }

  .main {
    margin-left: 0;
    width: 100%;
    max-width: 100%;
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
    padding: 0 14px 28px;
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
.hero {
    min-height: auto;

    padding: 23px 20px;
  }

  
.hero h2 {
    font-size: 24px;
  }

  .hero p {
    font-size: 10px;
  }  .hero-metrics {
    padding: 14px 8px;
  }

  .hero-metric {
    min-width: 75px;
  }

  
.hero-metric strong {    font-size: 16px;
  }  .stats-grid {
    grid-template-columns:
      1fr;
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

  .hero-divider {
    margin: 0 3px;
  }

  .hero-metric {
    min-width: 63px;
  }

  
.hero-metric span {
    font-size: 6px;
  }

  .hero-metric strong {
    font-size: 14px;
  }  .academic-summary-cards {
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

  .stat-body.dual-metric {
    flex-direction: column;

    gap: 8px;
  }

}

/* =========================================================
   STUDENT PORTAL
========================================================= */

.student-hero {
  position: relative;

  margin-top: 0;

  padding: 14px 20px;

  overflow: hidden;

  border: 1px solid
    var(--qb-border, #e2e8f0);

  border-radius: 16px;

  color: #111111;

  background: var(--qb-surface, #ffffff);

  box-shadow:
    0 5px 18px
    rgba(69, 61, 137, 0.035);
}

html[data-theme="dark"] .student-hero {
  border-color: var(--qb-border, #2d2938);
  color: #ffffff;
  background: var(--qb-surface, #17151f);
  box-shadow: 0 5px 18px rgba(0, 0, 0, 0.2);
}

.student-hero-main {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 18px;
  min-width: 0;
}
.student-hero-main > :deep(.portal-menu-button) {
  flex: 0 0 auto;
  align-self: flex-start;
}

.student-hero-text {
  min-width: 0;
  flex: 1 1 160px;
}

.student-header-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  justify-content: flex-end;
  flex: 0 1 auto;
  gap: 10px;
  min-width: 0;
  margin-left: auto;
}

.student-header-actions :deep(.portal-menu-button) {
  width: 42px;
  height: 42px;
  min-width: 42px;
  min-height: 42px;
  flex: 0 0 42px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;
  background: var(--qb-surface, #ffffff);
  box-shadow: none;
  color: #111111;
  font-size: 20px;
}

.student-header-actions :deep(.portal-menu-button:hover) {
  background: #f3f4f6;
}

html[data-theme="dark"] .student-header-actions :deep(.portal-menu-button) {
  border-color: #333333;
  background: #181818;
  color: #ffffff;
}

html[data-theme="dark"] .student-header-actions :deep(.portal-menu-button:hover) {
  background: #242424;
}


.student-language-translator {
  flex: 0 0 auto;
  min-width: 0;
}

.student-language-translator :deep(.language-translator-button) {
  border-color: var(--qb-border, #e2e8f0);
  color: #111111;
  background: var(--qb-surface, #ffffff);
}

html[data-theme="dark"] .student-language-translator :deep(.language-translator-button) {
  border-color: #333333;
  color: #ffffff;
  background: #181818;
}

.student-hero-text h2 {
  margin: 0;

  color: #111111;

  font-size: 20px;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

html[data-theme="dark"] .student-hero-text h2 {
  color: #ffffff;
}

/* =========================================================
   HEADER NOTIFICATION BELL + PANEL
========================================================= */

.student-hero.bell-open,
.student-hero.language-open {
  overflow: visible;
}

.bell-wrap {
  position: relative;

  flex: 0 0 auto;
}

.bell-button {
  position: relative;

  width: 42px;
  height: 42px;

  display: inline-flex;
  align-items: center;
  justify-content: center;

  padding: 0;

  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;

  background: var(--qb-surface, #ffffff);
  color: #111111;

  cursor: pointer;

  transition: background 0.2s ease;
}

.bell-button:hover {
  background: #f3f4f6;
}

html[data-theme="dark"] .bell-button {
  border-color: #333333;
  background: #181818;
  color: #ffffff;
}

html[data-theme="dark"] .bell-button:hover {
  background: #242424;
}

.bell-button svg {
  width: 20px;
  height: 20px;

  fill: none;

  stroke: #111111;
  stroke-width: 1.8;
}

html[data-theme="dark"] .bell-button svg {
  stroke: #ffffff;
}

.bell-badge {
  position: absolute;
  top: -7px;
  right: -7px;

  min-width: 18px;
  height: 18px;
  padding: 0 5px;

  display: inline-flex;
  align-items: center;
  justify-content: center;

  border: 1.5px solid #ffffff;
  border-radius: 999px;

  background: #111111;
  color: #ffffff;

  font-size: 10px;
  font-weight: 800;
  line-height: 1;
}

.bell-panel {
  position: fixed;
  top: 0;
  left: 0;

  z-index: 60;

  width: min(340px, calc(100vw - 24px));
  max-height: min(430px, 62vh);

  display: flex;
  flex-direction: column;

  border: 1px solid var(--qb-border, #e8eaf2);
  border-radius: 14px;

  background: var(--qb-surface, #ffffff);
  color: var(--qb-text, #20213a);

  box-shadow: 0 18px 40px rgba(31, 27, 66, 0.22);

  overflow: hidden;
}

.bell-panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 12px 14px;

  border-bottom: 1px solid var(--qb-border, #e8eaf2);
}

.bell-panel-head strong {
  font-size: 13px;
  color: var(--qb-text, #23233d);
}

.bell-close {
  width: 28px;
  height: 28px;

  display: inline-flex;
  align-items: center;
  justify-content: center;

  padding: 0;

  border: 0;
  border-radius: 8px;

  background: var(--qb-surface-soft, #f1f2f8);
  color: var(--qb-text, #5a5f7a);

  font-size: 18px;
  line-height: 1;

  cursor: pointer;
}

.bell-close:hover {
  background: var(--qb-surface-soft, #e7e8f2);
}

.bell-panel-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 8px 14px;

  border-bottom: 1px solid var(--qb-border, #e8eaf2);

  background: var(--qb-surface-soft, #fafaff);

  font-size: 11px;
  color: var(--qb-muted, #6b7090);
}

.bell-panel-meta button {
  padding: 0;

  border: 0;

  background: transparent;
  color: var(--qb-primary-text, #453D89);

  font-size: 11px;
  font-weight: 700;

  cursor: pointer;
}

.bell-panel-meta button:disabled {
  opacity: 0.6;
  cursor: wait;
}

.bell-panel-list {
  flex: 1 1 auto;

  min-height: 60px;

  padding: 6px 8px;

  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}

.bell-state {
  padding: 20px 10px;

  text-align: center;

  font-size: 12px;
  color: var(--qb-muted, #6b7090);
}

.bell-state-error p {
  margin: 0 0 8px;
  color: #b4235a;
}

.bell-state-error button {
  padding: 5px 12px;

  border: 1px solid #e4e6f0;
  border-radius: 8px;

  background: var(--qb-surface, #fff);
  color: var(--qb-primary-text, #453D89);

  font-size: 11.5px;
  font-weight: 700;

  cursor: pointer;
}

.bell-item {
  display: flex;
  gap: 9px;

  padding: 9px 8px;

  border-radius: 10px;
}

.bell-item + .bell-item {
  margin-top: 2px;
}

.bell-item.unread {
  background: #f7f3fb;
}

.bell-dot {
  flex: 0 0 auto;

  width: 7px;
  height: 7px;
  margin-top: 6px;

  border-radius: 50%;

  background: #d7d9e6;
}

.bell-dot.show {
  background: var(--qb-magenta-light, #C8499A);
  box-shadow: 0 0 0 3px rgba(200, 73, 154, 0.16);
}

.bell-item-body {
  min-width: 0;
  flex: 1 1 auto;
}

.bell-item-title {
  margin: 0;

  font-size: 12.5px;
  font-weight: 700;
  color: var(--qb-text, #23233d);

  overflow-wrap: anywhere;
}

.bell-item-desc {
  margin: 3px 0 0;

  font-size: 11.5px;
  line-height: 1.4;
  color: var(--qb-muted, #5d6280);

  overflow-wrap: anywhere;
}

.bell-item-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;

  margin-top: 5px;

  font-size: 10.5px;
  color: var(--qb-muted, #8a8fae);
}

.bell-item-meta button {
  flex: 0 0 auto;

  padding: 3px 8px;

  border: 1px solid #e4e6f0;
  border-radius: 7px;

  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453D89);

  font-size: 10.5px;
  font-weight: 600;

  cursor: pointer;
}

.bell-item-meta button:disabled {
  opacity: 0.6;
  cursor: wait;
}

.bell-view-all {
  display: block;

  padding: 10px 14px;

  border-top: 1px solid #eef0f6;

  background: var(--qb-surface-soft, #fafaff);
  color: var(--qb-primary-text, #453D89);

  font-size: 12px;
  font-weight: 700;
  text-align: center;
  text-decoration: none;
}

.bell-view-all:hover {
  background: #f2f2fb;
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

/* Internal scroll for dashboard card content (keeps headers visible). */
.scroll-body {
  max-height: 220px;
  overflow-y: auto;
  overflow-x: hidden;
  min-height: 0;
  scrollbar-width: thin;
}

.scroll-body::-webkit-scrollbar {
  width: 8px;
}

.scroll-body::-webkit-scrollbar-track {
  background: transparent;
}

.scroll-body::-webkit-scrollbar-thumb {
  background: var(--qb-surface-muted, #c7cbe0);

  border-radius: 999px;
}

.scroll-body::-webkit-scrollbar-thumb:hover {
  background: var(--qb-surface-muted, #b0b5d2);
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

.holiday-panel {
  grid-column: 1 / -1;
}

.holiday-panel .panel-icon {
  color: #fff;
  background: linear-gradient(135deg, #453D89 0%, #C8499A 100%);
}

@media (max-width: 1100px) {
  .student-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .student-hero-main {
    align-items: center;
    flex-wrap: nowrap;
    gap: 8px;
  }

  .student-hero-text {
    flex: 1 1 0;
    min-width: 0;
  }

  .student-header-actions {
    flex: 0 0 auto;
    width: auto;
    margin-left: auto;
    justify-content: flex-end;
    gap: 6px;
    flex-wrap: nowrap;
  }

  .student-header-actions :deep(.portal-menu-button),
  .student-header-actions .bell-button,
  .student-header-actions :deep(.language-translator-button) {
    width: 34px;
    height: 34px;
    min-width: 34px;
    min-height: 34px;
    flex: 0 0 34px;
    border-radius: 10px;
  }

  .student-header-actions :deep(.language-translator-button) {
    padding: 0;
    gap: 2px;
  }

  .student-header-actions :deep(.language-translator-globe) {
    width: 16px;
    height: 16px;
  }

  .student-header-actions :deep(.language-translator-caret) {
    width: 9px;
    height: 7px;
  }

  .student-hero-text h2 {
    font-size: 16px;
  }
.scroll-body {
  max-height: 220px;
  overflow-y: auto;
  overflow-x: hidden;
  min-height: 0;
  scrollbar-width: thin;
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

  background: var(--qb-surface, #ffffff);

  border-right: 1px solid var(--qb-border, #e2e8f0);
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

  border: 1px solid var(--qb-border, #e2e8f0);

  border-radius: 12px;

  background: var(--qb-surface-soft, #f8f7fd);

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
  color: var(--qb-muted, #64748b);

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


.student-dashboard,
.student-main-content {
  width: 100%;
  min-width: 0;
  min-height: 0;
  box-sizing: border-box;
}

@media (max-width: 1024px) {
  .student-main-content {
    margin-left: 0;
    width: 100%;
  }

  .student-hero {
    margin-top: 0;
  }
}

@media (max-width: 650px) {
  .student-hero {
    margin-top: 0;
    padding: 14px 16px;
  }

  .student-hero-text {
    width: 100%;
    min-width: 0;
  }

  .student-hero-text h2 {
    font-size: 16px;
    line-height: 1.35;
    overflow-wrap: anywhere;
  }
}
</style>

<style>
/* Student dashboard: prevent Today's Classes content overlapping on mobile */
@media (max-width: 650px) {
  .student-dashboard .student-grid > * {
    min-width: 0;
  }

  .student-dashboard .student-grid .panel,
  .student-dashboard .student-grid .panel-body,
  .student-dashboard .student-grid .scroll-body {
    min-width: 0;
    max-width: 100%;
  }

  .student-dashboard .student-grid .upcoming-item {
    min-width: 0;
    max-width: 100%;
  }

  .student-dashboard .student-grid .upcoming-item *,
  .student-dashboard .student-grid .schedule-course,
  .student-dashboard .student-grid .course-name {
    min-width: 0;
    max-width: 100%;
    overflow-wrap: anywhere;
    white-space: normal;
  }
}
</style>

<style>
/* Fix student Today's Classes cards on mobile */
@media (max-width: 650px) {
  .student-dashboard .student-grid > .panel .student-list > li {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-start;
    gap: 8px;
    width: 100%;
    min-width: 0;
    box-sizing: border-box;
    overflow: hidden;
  }

  .student-dashboard .student-grid > .panel .student-list > li > * {
    width: 100%;
    max-width: 100%;
    min-width: 0;
    box-sizing: border-box;
    white-space: normal;
    overflow-wrap: anywhere;
    word-break: normal;
  }

  .student-dashboard .student-grid > .panel .student-list > li span,
  .student-dashboard .student-grid > .panel .student-list > li strong {
    white-space: normal;
    overflow-wrap: anywhere;
  }
}

.stat-spark {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  margin-top: 8px;
  overflow: hidden;
}
</style>
