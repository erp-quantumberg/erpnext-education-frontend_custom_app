<template>
  <div class="admin-layer">
    <div class="admin-header">
      <button type="button" class="admin-back" aria-label="Back to chat information" v-on:click="$emit('back')">
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </button>
      <span class="admin-title">Group admins</span>
    </div>
    <div class="admin-scroll">
      <div v-if="!editable" class="admin-note">Admins are set automatically for this group.</div>
      <div class="admin-section-title">Current admins</div>
      <div class="admin-row" v-for="admin in adminMembers" v-bind:key="admin.user">
        <span class="admin-shield" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="16" height="16"><path d="M12 3l7 3v5.5c0 4.2-2.8 7.6-7 9.5-4.2-1.9-7-5.3-7-9.5V6z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M9 12l2 2 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </span>
        <span class="admin-copy">
          <span class="admin-name">{{ admin.display_name }}</span>
          <span class="admin-source">{{ admin.source }}</span>
        </span>
      </div>
      <div v-if="adminMembers.length === 0" class="admin-empty">No group admins right now.</div>
      <div v-if="editable && canManage" class="admin-section-title">Change admins</div>
      <div v-if="editable && canManage" class="admin-row" v-for="member in eligibleMembers" v-bind:key="'edit-' + member.user">
        <span class="admin-member-name">{{ member.display_name || member.user }}</span>
        <button
          type="button"
          class="admin-change-btn"
          v-bind:class="isAdmin(member.user) ? 'admin-change-remove' : ''"
          v-bind:disabled="busy"
          v-on:click="toggle(member)"
        >{{ isAdmin(member.user) ? 'Dismiss' : 'Make admin' }}</button>
      </div>
      <div v-if="errorText" class="admin-error">{{ errorText }}</div>
    </div>
  </div>
</template>

<script>
import { apiPost } from '@/lib/api'

export default {
  name: 'GroupAdminsPanel',
  props: {
    group: {
      type: String,
      default: ''
    },
    members: {
      type: Array,
      default: function() {
        return []
      }
    },
    admins: {
      type: Array,
      default: function() {
        return []
      }
    },
    canManage: {
      type: Boolean,
      default: false
    },
    editable: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      busy: false,
      errorText: ''
    }
  },
  computed: {
    adminMembers() {
      var list = []
      var i = 0
      while (i < this.admins.length) {
        var admin = this.admins[i] || {}
        var user = String(admin.user || '')
        list.push({
          user: user,
          display_name: this.displayName(user),
          source: String(admin.source || '')
        })
        i = i + 1
      }
      return list
    },
    eligibleMembers() {
      var list = []
      var i = 0
      while (i < this.members.length) {
        var member = this.members[i]
        if (member && (member.role_label === 'Admin' || member.role_label === 'Instructor')) {
          list.push(member)
        }
        i = i + 1
      }
      return list
    }
  },
  methods: {
    displayName(user) {
      var i = 0
      while (i < this.members.length) {
        var member = this.members[i]
        if (member && member.user === user) {
          return String(member.display_name || user)
        }
        i = i + 1
      }
      return String(user)
    },
    isAdmin(user) {
      var i = 0
      while (i < this.admins.length) {
        var admin = this.admins[i] || {}
        if (admin.user === user) {
          return true
        }
        i = i + 1
      }
      return false
    },
    toggle(member) {
      if (this.busy || !this.group || !member || !member.user) {
        return
      }
      var self = this
      var method = this.isAdmin(member.user) ? 'dismiss_group_member' : 'promote_group_member'
      var successText = this.isAdmin(member.user) ? 'Group admin dismissed.' : 'Group admin added.'
      this.busy = true
      this.errorText = ''
      apiPost('/api/method/frontend_custom_app.api.messages.' + method, {
        group: this.group,
        member: member.user
      }).then(function() {
        self.busy = false
        self.$emit('toast', { text: successText, error: false })
        self.$emit('changed')
      }).catch(function(e) {
        self.errorText = e && e.message ? e.message : 'Unable to change group admins.'
        self.busy = false
        self.$emit('toast', { text: self.errorText, error: true })
      })
    }
  }
}
</script>

<style scoped>
.admin-layer {
  position: absolute;
  z-index: 5;
  inset: 0;
  display: flex;
  flex-direction: column;
  background: var(--qb-surface, #ffffff);
}
.admin-header {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 58px;
  padding: calc(10px + env(safe-area-inset-top)) 12px 10px 12px;
  box-sizing: border-box;
  border-bottom: 1px solid #f1edf9;
  background: linear-gradient(105deg, #453D89, #C8499A);
  color: #ffffff;
}
.admin-back {
  width: 36px;
  height: 36px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.42);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
  cursor: pointer;
}
.admin-title {
  font-size: 15px;
  font-weight: 700;
}
.admin-scroll {
  flex: 1 1 auto;
  overflow-y: auto;
  padding: 14px 14px 24px 14px;
}
.admin-note {
  margin-bottom: 14px;
  padding: 10px 12px;
  border-radius: 12px;
  background: #f7f4ff;
  color: #5e5589;
  font-size: 12px;
  line-height: 1.4;
}
html[data-theme="dark"] .admin-note {
  background: var(--qb-surface-muted, #2a2636);
  color: var(--qb-muted, #b8b4c8);
}
.admin-section-title {
  margin: 12px 0 8px 0;
  color: #6a628c;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.admin-row {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 48px;
  padding: 8px 10px;
  margin-bottom: 8px;
  border-radius: 12px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 4px 14px rgba(69, 61, 137, 0.08);
}
.admin-shield {
  width: 32px;
  height: 32px;
  display: inline-flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--qb-surface-soft, #f1ecff);
  color: #6b5bd6;
}
.admin-copy {
  display: flex;
  flex: 1 1 auto;
  flex-direction: column;
  min-width: 0;
}
.admin-name,
.admin-member-name {
  overflow: hidden;
  color: #322d52;
  font-size: 13px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.admin-member-name {
  flex: 1 1 auto;
}
.admin-source {
  color: var(--qb-muted, #8a83aa);
  font-size: 11px;
}
.admin-empty,
.admin-error {
  padding: 8px 2px;
  color: var(--qb-muted, #8a83aa);
  font-size: 12px;
}
.admin-error {
  color: #b64066;
}
.admin-change-btn {
  flex: 0 0 auto;
  padding: 7px 10px;
  border: 1px solid #ded6f6;
  border-radius: 999px;
  background: linear-gradient(105deg, #453D89, #C8499A);
  color: #ffffff;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}
.admin-change-remove {
  background: var(--qb-surface, #ffffff);
  color: #6b5bd6;
}
.admin-change-btn:disabled {
  opacity: 0.5;
  cursor: default;
}
</style>
