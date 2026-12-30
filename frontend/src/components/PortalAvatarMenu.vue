<template>
  <div class="portal-avatar-menu-wrap" ref="wrap">
    <button
      ref="button"
      type="button"
      class="portal-avatar-button"
      :aria-expanded="open ? 'true' : 'false'"
      aria-label="Account menu"
      @click.stop="open = !open"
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

    <template v-if="open">
      <button
        type="button"
        class="portal-avatar-backdrop"
        aria-label="Close account menu"
        @click.stop="close"
      ></button>

      <div ref="menu" class="portal-avatar-menu" @click.stop>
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
    </template>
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
      this.open = false
    },
  },
  mounted() {
    var self = this
    this.onDocumentClick = function(event) {
      if (!self.open) return
      var wrap = self.$refs.wrap
      if (wrap && wrap.contains(event.target)) return
      self.open = false
    }
    this.onDocumentKey = function(event) {
      if (event.key === 'Escape') {
        self.open = false
      }
    }
    document.addEventListener('click', this.onDocumentClick)
    document.addEventListener('keydown', this.onDocumentKey)
  },
  beforeUnmount() {
    if (this.onDocumentClick) {
      document.removeEventListener('click', this.onDocumentClick)
    }
    if (this.onDocumentKey) {
      document.removeEventListener('keydown', this.onDocumentKey)
    }
  },
  methods: {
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

.portal-avatar-backdrop {
  position: fixed;
  inset: 0;
  z-index: 8900;
  border: 0;
  padding: 0;
  margin: 0;
  background: rgba(15, 23, 42, 0.32);
  cursor: pointer;
}

.portal-avatar-menu {
  position: absolute;
  z-index: 8950;
  top: calc(100% + 8px);
  right: 0;
  width: min(262px, calc(100vw - 24px));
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

.portal-avatar-menu-row :deep(.language-translator) {
  display: flex;
  align-items: center;
  gap: 6px;
}

.portal-avatar-menu-row :deep(.language-translator-select) {
  display: none;
}

.portal-avatar-menu-row :deep(.language-translator-button) {
  width: 42px;
  height: 30px;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 0;
}

.portal-avatar-menu-row :deep(.language-translator-button svg) {
  width: 18px;
  height: 18px;
}

.portal-avatar-menu-row :deep(.language-translator-menu) {
  top: calc(100% + 6px);
  right: 0;
  left: auto;
  min-width: 130px;
  z-index: 9000;
}

.portal-avatar-menu-row :deep(.portal-theme-toggle) {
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
