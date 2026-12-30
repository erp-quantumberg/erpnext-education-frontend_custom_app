<template>
  <div v-if="studentMode && !embedded" class="mobile-app-shell">
    <header
      class="mobile-app-header"
      :class="{ 'mobile-app-header-dashboard': isDashboard }"
    >
      <div class="mobile-app-header-row">
        <div class="mobile-app-header-title" :class="{ 'is-dashboard-brand': isDashboard, 'has-page-icon': !!pageIcon }">
          <template v-if="isDashboard">
            <button type="button" class="mobile-brand-home" aria-label="Go to dashboard" @click="goDashboardTop">
              <span class="mobile-brand-mark" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="m3 10.5 9-7 9 7" />
                  <path d="M5.5 9.5V20h13V9.5" />
                  <path d="M9.5 20v-6h5v6" />
                </svg>
              </span>
              <span class="mobile-brand-name">Qdynamics</span>
            </button>
          </template>
          <template v-else>
            <span v-if="pageIcon" class="mobile-title-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path v-for="(d, idx) in pageIcon" :key="idx" :d="d" />
              </svg>
            </span>
            <span class="mobile-title-text">{{ headerTitle }}</span>
          </template>
        </div>

        <div class="mobile-app-header-actions">
          <router-link
            to="/messages"
            class="mobile-app-header-icon"
            active-class="mobile-app-header-icon-active"
            aria-label="Messages"
            title="Messages"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H8l-4 2.5V11.5a7.5 7.5 0 0 1 7.5-7.5h1A7.5 7.5 0 0 1 20 11.5Z" />
              <path d="M8.5 11.5h7" />
            </svg>
            <span v-if="unreadMessages" class="mobile-app-header-badge">
              {{ unreadMessages > 9 ? '9+' : unreadMessages }}
            </span>
          </router-link>

          <router-link
            to="/student-notifications"
            class="mobile-app-header-icon"
            active-class="mobile-app-header-icon-active"
            aria-label="Notifications"
            title="Notifications"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
              <path d="M13.7 21a2 2 0 0 1-3.4 0" />
            </svg>
            <span v-if="unreadNotifications" class="mobile-app-header-badge">
              {{ unreadNotifications > 9 ? '9+' : unreadNotifications }}
            </span>
          </router-link>

          <PortalAvatarMenu
            :name="displayName"
            :photo="avatarPhoto"
            account-label="Student Account"
          />
        </div>
      </div>
    </header>
  </div>
</template>

<script>
import { getContext, portalMode } from '@/lib/context'
import { apiGet } from '@/lib/api'
import PortalAvatarMenu from '@/components/PortalAvatarMenu.vue'

var PAGE_TITLES = {
  Home: 'Dashboard',
  Students: 'My Students',
  Timetable: 'Schedule',
  Grades: 'Grades',
  Fees: 'Fees',
  Attendance: 'Attendance',
  Messages: 'Messages',
  AskDoubt: 'Ask a Doubt',
  StudentNotifications: 'Notifications',
  InstructorDashboard: 'Dashboard',
}

var PAGE_ICONS = {
  Timetable: ['M3 5.5h18v15H3z', 'M8 3v4M16 3v4M3 10h18', 'M8 14h3M13 14h3M8 17.5h3'],
  Grades: ['M7 4h7l4 4v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z', 'M14 4v4h4', 'm9 13.5 1.8 1.8L15 11'],
  Fees: ['M12 3v18', 'M16 7.5c0-1.93-1.79-3.5-4-3.5S8 5.57 8 7.5 9.79 11 12 11s4 1.57 4 3.5S14.21 18 12 18s-4-1.57-4-3.5'],
  Attendance: ['M8 3v3M16 3v3M4 9h16', 'M3 5h18v16H3z', 'm9 14.5 2 2 4-4.5'],
  AskDoubt: ['M4 19.5A2.5 2.5 0 0 1 6.5 17H20', 'M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z', 'M8 7h7M8 10h5'],
  StudentNotifications: ['M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9', 'M13.7 21a2 2 0 0 1-3.4 0'],
  Messages: ['M20 11.5a7.5 7.5 0 0 1-7.5 7.5H8l-4 2.5V11.5a7.5 7.5 0 0 1 7.5-7.5h1A7.5 7.5 0 0 1 20 11.5Z', 'M8.5 11.5h7'],
}

export default {
  name: 'MobileAppHeader',
  inject: {
    isEmbeddedDashboard: {
      default: function() { return false },
    },
  },
  components: {
    PortalAvatarMenu,
  },
  data() {
    return {
      studentMode: false,
      displayName: 'Student',
      avatarPhoto: '',
      unreadNotifications: 0,
      unreadMessages: 0,
    }
  },
  computed: {
    embedded() {
      var fn = this.isEmbeddedDashboard
      return (typeof window !== 'undefined' && window.self !== window.top)
        || (fn && fn())
        || (this.$route && this.$route.query.embed === '1')
    },
    isDashboard() {
      return this.$route && this.$route.name === 'Home'
    },
    greeting() {
      var hour = new Date().getHours()
      if (hour >= 5 && hour < 12) return 'Good morning'
      if (hour >= 12 && hour < 17) return 'Good afternoon'
      if (hour >= 17 && hour < 21) return 'Good evening'
      return 'Good night'
    },
    headerTitle() {
      if (this.isDashboard) {
        return 'Qdynamics'
      }
      return PAGE_TITLES[this.$route && this.$route.name] || 'Qdynamics'
    },
    pageIcon() {
      return PAGE_ICONS[this.$route && this.$route.name] || null
    },
  },
  watch: {
    $route() {
      this.syncBodyClass()
    },
    studentMode() {
      this.syncBodyClass()
    },
    embedded() {
      this.syncBodyClass()
    },
  },
  mounted() {
    var self = this
    getContext().then(function(ctx) {
      self.studentMode = portalMode(ctx) === 'student'
      self.applyContextProfile(ctx)
      self.syncBodyClass()
      if (self.studentMode) {
        self.loadUnreadCounts()
        window.addEventListener('student-notifications-updated', self.loadUnreadCounts)
        window.addEventListener('messages-updated', self.loadUnreadCounts)
      }
      self.onDisplayName = function(event) {
        if (event && event.detail && typeof event.detail === 'object') {
          if (event.detail.name) self.displayName = event.detail.name
          if (event.detail.photo !== undefined) self.avatarPhoto = event.detail.photo || ''
        } else if (event && event.detail) {
          self.displayName = event.detail
        }
      }
      window.addEventListener('student-display-name', self.onDisplayName)
      window.addEventListener('student-profile-updated', self.onDisplayName)
    }).catch(function() {
      self.studentMode = false
      self.syncBodyClass()
    })
  },
  methods: {
    applyContextProfile(ctx) {
      var student = ctx && ctx.student ? ctx.student : null
      this.displayName = (student && (student.student_name || student.full_name))
        || (ctx && (ctx.full_name || ctx.user_name))
        || 'Student'
      this.avatarPhoto = (student && (student.image || student.student_image || student.custom_image)) || ''
    },
    goDashboardTop() {
      var scrollTop = function() {
        window.scrollTo({ top: 0, behavior: 'smooth' })
        var main = document.querySelector('.portal-content')
        if (main && main.scrollTo) main.scrollTo({ top: 0, behavior: 'smooth' })
        var inner = document.querySelector('.portal-content-inner')
        if (inner && inner.scrollTo) inner.scrollTo({ top: 0, behavior: 'smooth' })
      }
      if (this.$route && (this.$route.name === 'Home' || this.$route.path === '/')) {
        scrollTop()
        return
      }
      var self = this
      this.$router.push('/').then(function() {
        self.$nextTick(scrollTop)
      }).catch(function() {
        scrollTop()
      })
    },
    syncBodyClass() {
      document.body.classList.toggle('has-mobile-app-shell', Boolean(this.studentMode && !this.embedded))
    },
    loadUnreadCounts() {
      var self = this
      apiGet(
        '/api/method/frontend_custom_app.api.student_notifications.get_student_notifications',
        { limit: 1 }
      ).then(function(result) {
        var count = (result && result.unread_count) || (result && result.message && result.message.unread_count) || 0
        self.unreadNotifications = Number(count) || 0
      }).catch(function() {
        self.unreadNotifications = 0
      })
      apiGet('/api/method/frontend_custom_app.api.messages.get_unread_counts').then(function(result) {
        var count = (result && result.unread_count) || (result && result.message && result.message.unread_count) || 0
        self.unreadMessages = Number(count) || 0
      }).catch(function() {
        self.unreadMessages = 0
      })
    },
  },
  beforeUnmount() {
    document.body.classList.remove('has-mobile-app-shell')
    window.removeEventListener('student-notifications-updated', this.loadUnreadCounts)
    window.removeEventListener('messages-updated', this.loadUnreadCounts)
    if (this.onDisplayName) {
      window.removeEventListener('student-display-name', this.onDisplayName)
      window.removeEventListener('student-profile-updated', this.onDisplayName)
    }
  },
}
</script>

<style scoped>
.mobile-app-shell {
  display: none;
}

@media (max-width: 1023px) {
  .mobile-app-shell {
    display: block;
  }

  .mobile-app-header {
    position: fixed;
    z-index: 8800;
    top: 0;
    left: 0;
    right: 0;
    box-sizing: border-box;
    padding: calc(8px + env(safe-area-inset-top, 0px)) 14px 8px;
    border-bottom: 1px solid rgba(231, 221, 240, 0.72);
    background: rgba(255, 255, 255, 0.72);
    background: color-mix(in srgb, var(--qb-surface, #ffffff) 68%, transparent);
    -webkit-backdrop-filter: blur(22px) saturate(170%);
    backdrop-filter: blur(22px) saturate(170%);
    box-shadow: 0 2px 18px rgba(69, 61, 137, 0.06);
    color: var(--qb-text, #321247);
  }

  html[data-theme="dark"] .mobile-app-header {
    border-bottom-color: rgba(58, 52, 80, 0.9);
    box-shadow: 0 2px 18px rgba(0, 0, 0, 0.28);
  }

  body.messages-chat-open .mobile-app-header {
    display: none !important;
  }

  .mobile-app-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    min-height: 40px;
  }

  .mobile-app-header-title {
    flex: 1 1 auto;
    min-width: 0;
    font-size: 18px;
    font-weight: 800;
    line-height: 1.2;
    color: var(--qb-text-strong, #251032);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .mobile-app-header-title.is-dashboard-brand,
  .mobile-app-header-title.has-page-icon {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    overflow: visible;
  }

  .mobile-brand-home {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 0;
    margin: 0;
    border: 0;
    background: transparent;
    color: inherit;
    font: inherit;
    cursor: pointer;
    min-width: 0;
    -webkit-tap-highlight-color: transparent;
  }

  .mobile-brand-mark,
  .mobile-title-icon {
    width: 36px;
    height: 36px;
    flex: 0 0 36px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 12px;
    background: var(--qb-brand-gradient);
    color: #ffffff;
    box-shadow: 0 6px 14px rgba(200, 73, 154, 0.2);
  }
  .mobile-brand-mark svg,
  .mobile-title-icon svg {
    width: 19px;
    height: 19px;
    display: block;
  }
  .mobile-brand-name,
  .mobile-title-text {
    min-width: 0;
    font-size: 19px;
    font-weight: 800;
    line-height: 1.2;
    color: var(--qb-text-strong, #251032);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .mobile-app-header-actions {
    flex: 0 0 auto;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 7px;
  }

  .mobile-app-header-icon {
    position: relative;
    width: 40px;
    height: 40px;
    flex: 0 0 40px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    border: 1px solid rgba(231, 221, 240, 0.9);
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.72);
    background: color-mix(in srgb, var(--qb-surface, #ffffff) 76%, transparent);
    -webkit-backdrop-filter: blur(10px);
    backdrop-filter: blur(10px);
    color: var(--qb-primary-text, #453d89);
    text-decoration: none;
    -webkit-tap-highlight-color: transparent;
    box-shadow: 0 2px 8px rgba(69, 61, 137, 0.05);
  }

  html[data-theme="dark"] .mobile-app-header-icon {
    border-color: rgba(58, 52, 80, 0.95);
  }

  .mobile-app-header-icon svg {
    width: 20px;
    height: 20px;
  }

  .mobile-app-header-icon-active {
    color: #ffffff;
    border-color: transparent;
    background: var(--qb-brand-gradient);
    box-shadow: 0 6px 14px rgba(200, 73, 154, 0.24);
  }

  .mobile-app-header-badge {
    position: absolute;
    top: -5px;
    right: -5px;
    min-width: 16px;
    height: 16px;
    padding: 0 4px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    border-radius: 999px;
    background: var(--qb-brand-gradient);
    color: #ffffff;
    font-size: 9px;
    font-weight: 800;
    line-height: 1;
  }

  .mobile-avatar-button {
    width: 40px;
    height: 40px;
    flex: 0 0 40px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    border: 1px solid rgba(255, 255, 255, 0.35);
    border-radius: 50%;
    background: var(--qb-brand-gradient);
    color: #ffffff;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
    box-shadow: 0 6px 14px rgba(200, 73, 154, 0.2);
  }

  .mobile-avatar-backdrop {
    position: fixed;
    inset: 0;
    z-index: 8900;
    border: 0;
    padding: 0;
    margin: 0;
    background: rgba(15, 23, 42, 0.32);
    cursor: pointer;
  }

  .mobile-avatar-menu {
    position: absolute;
    z-index: 8950;
    top: calc(100% + 6px);
    right: 12px;
    width: min(262px, calc(100vw - 24px));
    box-sizing: border-box;
    padding: 12px;
    border: 1px solid var(--qb-border, #e7ddf0);
    border-radius: 18px;
    background: var(--qb-surface, #ffffff);
    box-shadow: 0 16px 40px rgba(15, 23, 42, 0.22);
    color: var(--qb-text, #321247);
  }

  .mobile-avatar-menu-head {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 4px 12px;
    border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  }

  .mobile-avatar-menu-badge {
    width: 36px;
    height: 36px;
    flex: 0 0 36px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: var(--qb-brand-gradient);
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
  }

  .mobile-avatar-menu-head strong {
    display: block;
    font-size: 13px;
    color: var(--qb-text-strong, #251032);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .mobile-avatar-menu-head small {
    display: block;
    margin-top: 2px;
    font-size: 11px;
    color: var(--qb-muted, #75657d);
  }

  .mobile-avatar-menu-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 11px 4px;
    border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  }

  .mobile-avatar-menu-label {
    font-size: 13px;
    font-weight: 700;
    color: var(--qb-text, #321247);
  }

  .mobile-avatar-menu-row :deep(.language-translator) {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .mobile-avatar-menu-row :deep(.language-translator-select) {
    display: none;
  }

  .mobile-avatar-menu-row :deep(.language-translator-button) {
    width: 42px;
    height: 30px;
    padding: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    font-size: 0;
  }

  .mobile-avatar-menu-row :deep(.language-translator-button svg) {
    width: 18px;
    height: 18px;
  }

  .mobile-avatar-menu-row :deep(.language-translator-menu) {
    top: calc(100% + 6px);
    right: 0;
    left: auto;
    min-width: 130px;
    z-index: 9000;
  }

  .mobile-avatar-menu-row :deep(.portal-theme-toggle) {
    transform: scale(0.88);
    transform-origin: right center;
  }

  .mobile-avatar-logout {
    width: 100%;
    margin-top: 10px;
    min-height: 38px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    border: 1px solid var(--qb-border, #e7ddf0);
    border-radius: 12px;
    background: var(--qb-surface-soft, #f8f5fa);
    color: var(--qb-text, #321247);
    font: inherit;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
  }

  .mobile-avatar-logout:disabled {
    opacity: 0.6;
    cursor: wait;
  }
}

@media (max-width: 430px) {
  .mobile-app-header-title.has-page-icon,
  .mobile-brand-home { gap: 8px; }
  .mobile-title-text { font-size: 18px; }
}

@media (max-width: 360px) {
  .mobile-title-text { font-size: 17px; }
  .mobile-brand-mark, .mobile-title-icon { width: 34px; height: 34px; flex-basis: 34px; }
}

@media (min-width: 1024px) {
  .mobile-app-shell {
    display: none !important;
  }
}
</style>
