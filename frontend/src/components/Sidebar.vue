<template>
  <div class="sidebar-root">
    <PortalThemeToggle
      class="sidebar-theme-toggle"
    />
    <aside class="desktop-sidebar">
      <div class="sidebar-inner">
        <router-link to="/" class="brand brand-link" aria-label="Go to dashboard">
          <div class="brand-mark">Q</div>
          <div class="brand-text">
            <strong>Qdynamics</strong>
            <span>Student &amp; Parent Portal</span>
          </div>
        </router-link>

        <nav class="navigation">
          <template v-for="(section, index) in navSections" :key="'d-' + section.label">
            <p class="navigation-label" :class="{ 'education-label': index > 0 }">
              {{ section.label }}
            </p>

            <router-link
              v-for="item in section.items"
              :key="'d-' + item.to"
              :to="item.to"
              exact-active-class="navigation-active"
              active-class="navigation-active"
              class="navigation-item"
            >
              <span class="nav-icon">{{ item.icon }}</span>
              <span>{{ item.text }}</span>
              <span
                v-if="item.to === '/student-notifications' && unreadNotifications"
                class="nav-badge"
              >
                {{ unreadNotifications > 99 ? '99+' : unreadNotifications }}
              </span>
              <span
                v-if="item.to === '/messages' && unreadMessages"
                class="nav-badge"
              >
                {{ unreadMessages > 99 ? '99+' : unreadMessages }}
              </span>
            </router-link>
          </template>
        </nav>

        <button
          type="button"
          class="sidebar-logout"
          :disabled="loggingOut"
          @click="logout"
        >
          <span class="logout-icon">
            {{ loggingOut ? '…' : '↪' }}
          </span>
          <span>
            {{ loggingOut ? 'Logging out…' : 'Logout' }}
          </span>
        </button>

      </div>
    </aside>
  </div>
</template>

<script>
import { clearContext, getContext, portalMode } from '@/lib/context'
import { clearCsrfToken } from '@/lib/csrf'
import { apiGet } from '@/lib/api'
import PortalThemeToggle from '@/components/PortalThemeToggle.vue'

var STAFF_NAV = [
  {
    label: 'MAIN MENU',
    items: [
      { to: '/', icon: '⌂', text: 'Dashboard' },
      { to: '/messages', icon: '✉', text: 'Messages' },
    ],
  },
]

var STUDENT_NAV = [
  {
    label: 'MAIN MENU',
    items: [
      { to: '/', icon: '⌂', text: 'Dashboard' },
      { to: '/timetable', icon: '◷', text: 'Schedule' },
      { to: '/grades', icon: '★', text: 'Grades' },
      { to: '/fees', icon: '₹', text: 'Fees' },
      { to: '/attendance', icon: '✓', text: 'Attendance' },
      { to: '/messages', icon: '✉', text: 'Messages' },
      { to: '/doubts', icon: '?', text: 'Ask a Doubt' },
      { to: '/student-notifications', icon: '◉', text: 'Notifications' },
    ],
  },
]

var INSTRUCTOR_NAV = [
  {
    label: 'MAIN MENU',
    items: [
      { to: '/', icon: '⌂', text: 'Dashboard' },
      { to: '/students', icon: '♙', text: 'My Students' },
      { to: '/timetable', icon: '◷', text: 'Timetable' },
      { to: '/attendance', icon: '✓', text: 'Attendance' },
      { to: '/messages', icon: '✉', text: 'Messages' },
    ],
  },
]

export default {
  name: 'Sidebar',
  components: {
    PortalThemeToggle,
  },

  data() {
    return {
      loggingOut: false,
      unreadNotifications: 0,
      mode: '',
      unreadMessages: 0,
    }
  },

  computed: {
    navSections() {
      if (this.mode === 'student') {
        return STUDENT_NAV
      }

      if (this.mode === 'instructor') {
        return INSTRUCTOR_NAV
      }

      if (this.mode === 'staff') {
        return STAFF_NAV
      }

      return []
    },
  },

  mounted() {
    var self = this
    getContext().then(function(ctx) {
      self.mode = portalMode(ctx) || ''
      if (self.mode === 'student') {
        self.loadUnreadNotifications()
        self.loadUnreadMessages()
        window.addEventListener('student-notifications-updated', self.loadUnreadNotifications)
        window.addEventListener('messages-updated', self.loadUnreadMessages)
      }
      if (self.mode === 'staff' || self.mode === 'instructor') {
        self.loadUnreadMessages()
        window.addEventListener('messages-updated', self.loadUnreadMessages)
      }
    }).catch(function(error) {
      console.warn('Sidebar context error:', error)
      self.mode = ''
    })
  },

  methods: {
    loadUnreadNotifications() {
      var self = this
      return apiGet(
        '/api/method/frontend_custom_app.api.student_notifications.get_student_notifications',
        { limit: 1 }
      ).then(function(result) {
        var count = 0
        if (result && result.unread_count) {
          count = Number(result.unread_count)
        }
        if (!count && result && result.message && result.message.unread_count) {
          count = Number(result.message.unread_count)
        }
        self.unreadNotifications = count || 0
      }).catch(function(error) {
        self.unreadNotifications = 0
      })
    },

    loadUnreadMessages() {
      var self = this
      return apiGet('/api/method/frontend_custom_app.api.messages.get_unread_counts').then(function(result) {
        var count = 0
        if (result && result.unread_count) {
          count = Number(result.unread_count)
        }
        if (!count && result && result.message && result.message.unread_count) {
          count = Number(result.message.unread_count)
        }
        self.unreadMessages = count || 0
      }).catch(function(error) {
        self.unreadMessages = 0
      })
    },

    logout() {
      if (this.loggingOut) return

      this.loggingOut = true

      return fetch('/api/method/logout', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        },
      }).then(function(response) {
        if (!response.ok) {
          throw new Error('Logout failed with status ' + response.status)
        }
        sessionStorage.clear()
        localStorage.clear()
        clearContext()
        clearCsrfToken()
        window.top.location.href = '/login'
      }).catch(function(error) {
        console.error('Logout failed:', error)
        this.loggingOut = false
        window.alert('Unable to logout. Please try again.')
      }.bind(this))
    },
  },

  beforeUnmount() {
    document.body.classList.remove('sidebar-mobile-open')
    window.removeEventListener('student-notifications-updated', this.loadUnreadNotifications)
    window.removeEventListener('messages-updated', this.loadUnreadMessages)
  },
}
</script>

<style scoped>
.desktop-sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  width: 255px;
  height: 100vh;
  z-index: 1000;
  overflow: hidden;
  box-sizing: border-box;
  color: #ffffff;
  background: var(--theme-sidebar-bg, linear-gradient(105deg, #453D89, #C8499A));
  border-right: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow: 10px 0 40px rgba(34, 30, 69, 0.28);
}
.desktop-sidebar::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 18% 0%, rgba(255,255,255,0.18), transparent 34%),
    radial-gradient(circle at 85% 100%, rgba(255,255,255,0.10), transparent 30%);
  pointer-events: none;
}
.desktop-sidebar > .sidebar-inner { position: relative; z-index: 1; }

.sidebar-inner {
  width: 100%;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  padding: 28px 17px 20px;
  overflow-y: auto;
  overflow-x: hidden;
}

.desktop-sidebar .sidebar-inner {
  min-height: 0;
  overflow: hidden;
}

.desktop-sidebar .navigation {
  flex: 1 1 auto;
  min-height: 0;
  box-sizing: border-box;
  overflow-x: hidden;
  overflow-y: auto;
}

.desktop-sidebar .sidebar-logout {
  flex: 0 0 auto;
  margin: 16px 0 8px;
}

.sidebar-theme-toggle {
  position: fixed;
  z-index: 1001;
  left: 17px;
  bottom: 80px;
}

.drawer-theme-toggle {
  margin: 12px 0;
  align-self: flex-start;
}

.brand,
.mobile-brand,
.drawer-header {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
}

.brand {
  padding: 0 9px 30px;
}
.brand-link {
  text-decoration: none;
  color: inherit;
  cursor: pointer;
  border-radius: 14px;
}
.brand-link:hover .brand-mark {
  transform: translateY(-1px) scale(1.02);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.22);
}
.brand-link:hover .brand-text strong {
  opacity: 0.96;
}
.brand-mark { transition: transform 0.18s ease, box-shadow 0.18s ease; }

.brand-mark{
  width: 42px;
  height: 42px;
  flex: 0 0 42px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  color: #fff;
  font-size: 18px;
  font-weight: 800;
  background: rgba(255,255,255,0.16);
  border: 1px solid rgba(255,255,255,0.22);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18);
  backdrop-filter: blur(6px);
}

.brand-text {
  min-width: 0;
}

.brand-text strong{
  display: block;
  color: #f8fafc;
  font-size: 17px;
  font-weight: 800;
  letter-spacing: -0.01em;
  white-space: nowrap;
}

.brand-text span{
  display: block;
  margin-top: 3px;
  color: rgba(255, 255, 255, 0.72);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.02em;
  white-space: nowrap;
}

.navigation {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.navigation-label{
  margin: 0 10px 9px;
  color: rgba(255, 255, 255, 0.6);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.education-label {
  margin-top: 25px;
}

.navigation-item{
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 40px;
  box-sizing: border-box;
  padding: 10px 13px;
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.82);
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
  transition: color 0.2s ease, background 0.2s ease;
}

.nav-badge {
  min-width: 20px;
  margin-left: auto;
  padding: 2px 6px;
  border-radius: 999px;
  color: var(--qb-primary-text, #453d89);
  background: var(--qb-surface, #ffffff);
  font-size: 10px;
  font-weight: 800;
  line-height: 1.3;
  text-align: center;
}

.navigation-item { position: relative; }

.navigation-item:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.10);
  transform: translateX(2px);
}

.navigation-active {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.16);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.16), 0 8px 18px rgba(0,0,0,0.10);
  font-weight: 600;
}

.navigation-active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 22px;
  border-radius: 0 4px 4px 0;
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 0 12px rgba(255, 255, 255, 0.35);
}

.nav-icon{
  width: 22px;
  flex: 0 0 22px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 14px;
}

.sidebar-logout{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  min-height: 40px;
  margin: 16px 0 8px;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.2);
  color: #f8fafc;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  transition: background 0.2s ease, opacity 0.2s ease;
}

.sidebar-logout:hover:not(:disabled) {
  background: rgba(148, 163, 184, 0.1);
}

.sidebar-logout:disabled {
  opacity: 0.7;
  cursor: wait;
}

.logout-icon{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  line-height: 1;
}

.sidebar-bottom {
  margin-top: auto;
  padding-top: 25px;
}

.sidebar-status {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px;
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 12px;
  background: linear-gradient(105deg, #453D89, #C8499A);
}

.status-circle {
  width: 29px;
  height: 29px;
  flex: 0 0 29px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: rgba(34, 197, 94, 0.1);
}

.status-circle span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.1);
}

.sidebar-status strong{
  display: block;
  color: #f8fafc;
  font-size: 10px;
}

.sidebar-status small{
  display: block;
  margin-top: 3px;
  color: var(--qb-muted, #64748b);
  font-size: 8px;
}

.sidebar-version{
  display: flex;
  justify-content: space-between;
  padding: 15px 5px 0;
  color: var(--qb-text-soft, #475569);
  font-size: 8px;
}


@media (max-width: 1023px){
  .desktop-sidebar {
    display: none;
  }

  .sidebar-theme-toggle {
    display: none;
  }
}
</style>
