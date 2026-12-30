<template>
  <div class="portal-avatar-menu-wrap" ref="wrap">
    <button
      ref="button"
      type="button"
      class="portal-avatar-button"
      :aria-expanded="open ? 'true' : 'false'"
      aria-label="Account menu"
      @click.stop="toggle"
    >
      <img
        v-if="photoUrl && !photoBroken"
        :src="photoUrl"
        :alt="displayName"
        class="portal-avatar-image"
        @error="photoBroken = true"
      >
      <span v-else class="portal-avatar-initials">{{ initials }}</span>
    </button>

    <Teleport to="body">
      <button
        v-if="open"
        type="button"
        class="portal-avatar-backdrop"
        aria-label="Close account menu"
        @click.stop="close"
      ></button>

      <div
        v-if="open"
        ref="menu"
        class="portal-avatar-menu"
        :style="menuStyle"
        @click.stop
      >
        <div class="portal-avatar-menu-head">
          <span class="portal-avatar-menu-badge">
            <img
              v-if="photoUrl && !photoBroken"
              :src="photoUrl"
              :alt="displayName"
              class="portal-avatar-image"
              @error="photoBroken = true"
            >
            <span v-else>{{ initials }}</span>
          </span>
          <div class="portal-avatar-menu-meta">
            <strong>{{ displayName }}</strong>
            <small>{{ accountLabel }}</small>
          </div>
        </div>

        <div class="portal-avatar-menu-row">
          <span class="portal-avatar-menu-label">Language</span>
          <LanguageTranslator />
        </div>

        <div class="portal-avatar-menu-row">
          <span class="portal-avatar-menu-label">Theme</span>
          <PortalThemeToggle />
        </div>

        <button
          type="button"
          class="portal-avatar-logout"
          :disabled="loggingOut"
          @click="logout"
        >
          <span aria-hidden="true">↪</span>
          <span>{{ loggingOut ? 'Logging out…' : 'Logout' }}</span>
        </button>
      </div>
    </Teleport>
  </div>
</template>

<script>
import { clearContext } from '@/lib/context'
import { clearCsrfToken } from '@/lib/csrf'
import LanguageTranslator from '@/components/LanguageTranslator.vue'
import PortalThemeToggle from '@/components/PortalThemeToggle.vue'

export default {
  name: 'PortalAvatarMenu',
  components: {
    LanguageTranslator,
    PortalThemeToggle,
  },
  props: {
    name: {
      type: String,
      default: 'Student',
    },
    photo: {
      type: String,
      default: '',
    },
    accountLabel: {
      type: String,
      default: 'Student Account',
    },
  },
  data() {
    return {
      open: false,
      loggingOut: false,
      photoBroken: false,
      menuStyle: {},
    }
  },
  computed: {
    displayName() {
      var name = String(this.name || '').trim()
      return name || 'Student'
    },
    photoUrl() {
      return String(this.photo || '').trim()
    },
    initials() {
      var parts = this.displayName.split(/\s+/).filter(Boolean)
      if (!parts.length) return 'S'
      if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
      return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
    },
  },
  watch: {
    photoUrl() {
      this.photoBroken = false
    },
    $route() {
      this.close()
    },
  },
  mounted() {
    var self = this
    this.onDocumentClick = function(event) {
      if (!self.open) return
      var wrap = self.$refs.wrap
      var menu = self.$refs.menu
      if (wrap && wrap.contains(event.target)) return
      if (menu && menu.contains(event.target)) return
      self.close()
    }
    this.onDocumentKey = function(event) {
      if (event.key === 'Escape') {
        self.close()
      }
    }
    this.onViewportChange = function() {
      if (self.open) self.positionMenu()
    }
    document.addEventListener('click', this.onDocumentClick)
    document.addEventListener('keydown', this.onDocumentKey)
    window.addEventListener('resize', this.onViewportChange)
    window.addEventListener('scroll', this.onViewportChange, true)
  },
  beforeUnmount() {
    if (this.onDocumentClick) document.removeEventListener('click', this.onDocumentClick)
    if (this.onDocumentKey) document.removeEventListener('keydown', this.onDocumentKey)
    if (this.onViewportChange) {
      window.removeEventListener('resize', this.onViewportChange)
      window.removeEventListener('scroll', this.onViewportChange, true)
    }
  },
  methods: {
    toggle() {
      if (this.open) {
        this.close()
        return
      }
      this.open = true
      this.$nextTick(this.positionMenu)
    },
    positionMenu() {
      var btn = this.$refs.button
      if (!btn) return
      var rect = btn.getBoundingClientRect()
      var menuWidth = 262
      var gap = 8
      var right = Math.max(8, window.innerWidth - rect.right)
      var maxWidth = Math.max(220, window.innerWidth - 16)
      var width = Math.min(menuWidth, maxWidth)
      if (right + width > window.innerWidth - 8) {
        right = 8
      }
      this.menuStyle = {
        position: 'fixed',
        top: Math.round(rect.bottom + gap) + 'px',
        right: Math.round(right) + 'px',
        width: width + 'px',
        zIndex: 10050,
      }
    },
    close() {
      this.open = false
    },
    logout() {
      if (this.loggingOut) return
      this.loggingOut = true
      this.open = false
      return fetch('/api/method/logout', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
      }).then(function(response) {
        if (!response.ok) throw new Error('Logout failed')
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
}
</script>

<style scoped>
.portal-avatar-menu-wrap {
  position: relative;
  flex: 0 0 auto;
}

.portal-avatar-button {
  width: 40px;
  height: 40px;
  flex: 0 0 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  padding: 0;
  border: 1px solid rgba(255, 255, 255, 0.35);
  border-radius: 50%;
  background: var(--qb-brand-gradient);
  color: #ffffff;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  overflow: hidden;
  -webkit-tap-highlight-color: transparent;
  box-shadow: 0 6px 14px rgba(200, 73, 154, 0.2);
}

.portal-avatar-image {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.portal-avatar-initials {
  line-height: 1;
}
</style>

<style>
.portal-avatar-backdrop {
  position: fixed;
  inset: 0;
  z-index: 10040;
  border: 0;
  padding: 0;
  margin: 0;
  background: transparent;
  cursor: default;
}

.portal-avatar-menu {
  box-sizing: border-box;
  padding: 12px;
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 18px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 16px 40px rgba(15, 23, 42, 0.22);
  color: var(--qb-text, #321247);
}

.portal-avatar-menu-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 4px 12px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
}

.portal-avatar-menu-badge {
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
  overflow: hidden;
}

.portal-avatar-menu-badge .portal-avatar-image {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.portal-avatar-menu-meta {
  min-width: 0;
}

.portal-avatar-menu-head strong {
  display: block;
  font-size: 13px;
  color: var(--qb-text-strong, #251032);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.portal-avatar-menu-head small {
  display: block;
  margin-top: 2px;
  font-size: 11px;
  color: var(--qb-muted, #75657d);
}

.portal-avatar-menu-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 11px 4px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
}

.portal-avatar-menu-label {
  font-size: 13px;
  font-weight: 700;
  color: var(--qb-text, #321247);
}

.portal-avatar-menu-row .language-translator {
  display: flex;
  align-items: center;
  gap: 6px;
}

.portal-avatar-menu-row .language-translator-select {
  display: none;
}

.portal-avatar-menu-row .language-translator-button {
  width: 42px;
  height: 30px;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 0;
}

.portal-avatar-menu-row .language-translator-button svg {
  width: 18px;
  height: 18px;
}

.portal-avatar-menu-row .language-translator-menu {
  top: calc(100% + 6px);
  right: 0;
  left: auto;
  min-width: 130px;
  z-index: 10060;
}

.portal-avatar-menu-row .portal-theme-toggle {
  transform: scale(0.88);
  transform-origin: right center;
}

.portal-avatar-logout {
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

.portal-avatar-logout:disabled {
  opacity: 0.6;
  cursor: wait;
}
</style>
