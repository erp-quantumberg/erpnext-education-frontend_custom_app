<template>
  <header class="chat-header">
    <button type="button" class="back-btn" aria-label="Back to groups" v-on:click="$emit('back')">←</button>
    <button
      type="button"
      class="chat-avatar"
      v-bind:title="typeLabel + ' · View group details'"
      v-bind:aria-label="typeLabel + ' group type'"
      v-on:click="$emit('open-info')"
    >
      <span class="chat-avatar-text">{{ avatarText }}</span>
      <span class="type-badge" v-bind:title="typeLabel" v-bind:aria-label="typeLabel">
        <svg v-if="typeKey === 'staff'" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><circle cx="8" cy="5" r="2.4" fill="currentColor"/><path d="M3.5 13c.6-2.6 2.1-3.8 4.5-3.8s3.9 1.2 4.5 3.8" fill="currentColor"/></svg>
        <svg v-else-if="typeKey === 'class'" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M2.5 5.5L8 3l5.5 2.5L8 8z" fill="currentColor"/><path d="M4.5 7.5v3c0 1 1.6 1.8 3.5 1.8s3.5-.8 3.5-1.8v-3L8 9.2z" fill="currentColor"/></svg>
        <svg v-else-if="typeKey === 'custom'" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M8 2l1.7 3.5 3.8.6-2.7 2.7.6 3.8L8 10.9 4.6 12.6l.6-3.8L2.5 6.1l3.8-.6z" fill="currentColor"/></svg>
        <svg v-else viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><circle cx="5" cy="6" r="2" fill="currentColor"/><circle cx="11" cy="6" r="2" fill="currentColor"/><path d="M2 12c.5-2.4 1.7-3.5 3-3.5s2.5 1.1 3 3.5M8 12c.5-2.4 1.7-3.5 3-3.5s2.5 1.1 3 3.5" fill="currentColor"/></svg>
      </span>
    </button>
    <span class="chat-header-info">
      <span class="chat-title">{{ title }}</span>
      <span class="chat-meta" v-bind:class="typing ? 'chat-meta-typing' : ''" aria-live="polite">{{ meta }}</span>
      <span v-if="typing" class="chat-meta-dots" aria-hidden="true"><span></span><span></span><span></span></span>
    </span>
    <span v-if="visibleMembers.length > 0" class="member-stack" v-bind:title="memberTitle" v-on:click="$emit('open-members')">
      <span class="member-avatar" v-for="member in visibleMembers" v-bind:key="member.user || member.display_name">{{ memberInitials(member.display_name) }}</span>
      <span v-if="memberOverflow > 0" class="member-overflow">+{{ memberOverflow }}</span>
    </span>
    <span class="chat-header-actions">
      <span class="chat-action-group">
        <span v-if="hasMeetingActions" class="chat-call">
          <button
            type="button"
            class="round-icon-btn chat-call-desktop"
            v-if="showVideoAction"
            aria-label="Video meeting"
            title="Video meeting"
            v-on:click="runVideoAction"
          >
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M16 10l5-3v10l-5-3z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
          <button
            type="button"
            class="round-icon-btn chat-call-desktop"
            v-if="canStartMeeting"
            aria-label="Audio meeting"
            title="Audio meeting"
            v-on:click="runAudioAction"
          >
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6.5 4.5l3 4-1.8 2.2c.9 1.9 2.7 3.7 4.6 4.6l2.2-1.8 4 3-1 3.2c-.3.9-1.2 1.4-2.1 1.2C9.7 20 4 14.3 3.3 7.6c-.2-.9.3-1.8 1.2-2.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
          <button
            type="button"
            class="round-icon-btn chat-call-desktop"
            v-if="canOpenMeetings"
            aria-label="Meetings"
            title="Meetings"
            v-on:click="runMeetingsAction"
          >
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M3 10h18M8 3v4M16 3v4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
          </button>
          <span ref="callMenu" class="chat-call-compact">
            <button
              type="button"
              class="chat-call-compact-btn"
              v-bind:aria-expanded="callMenuOpen ? 'true' : 'false'"
              aria-label="Call options"
              v-on:click="toggleCallMenu"
            >Call</button>
            <span v-if="callMenuOpen" class="chat-call-menu" role="menu">
              <button v-if="showVideoAction" type="button" role="menuitem" v-on:click="runVideoAction">Video meeting</button>
              <button v-if="canStartMeeting" type="button" role="menuitem" v-on:click="runAudioAction">Audio meeting</button>
              <button v-if="showMeetingsAction" type="button" role="menuitem" v-on:click="runMeetingsAction">Meetings</button>
            </span>
          </span>
        </span>
        <button type="button" class="round-icon-btn chat-search-toggle" v-bind:class="searchOpen ? 'round-icon-btn-active' : ''" aria-label="Search in chat" title="Search in chat" v-on:click="$emit('toggle-search')">
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15 15l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
        </button>
        <button type="button" class="round-icon-btn chat-info-toggle" aria-label="Chat information" title="Chat information" v-on:click="$emit('open-info')">
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 10.5v6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="12" cy="7.5" r="1" fill="currentColor"/></svg>
        </button>
        <span class="chat-more">
          <button type="button" class="round-icon-btn" aria-label="More chat options" title="More chat options" v-bind:aria-expanded="moreOpen ? 'true' : 'false'" v-on:click="$emit('toggle-more')">
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="5" r="1.7" fill="currentColor"/><circle cx="12" cy="12" r="1.7" fill="currentColor"/><circle cx="12" cy="19" r="1.7" fill="currentColor"/></svg>
          </button>
          <span v-if="moreOpen" class="chat-more-menu">
            <button v-if="showVideoAction" type="button" class="chat-more-item chat-more-item-compact" v-on:click="runVideoAction">Video meeting</button>
            <button v-if="canStartMeeting" type="button" class="chat-more-item chat-more-item-compact" v-on:click="runAudioAction">Audio meeting</button>
            <button v-if="showMeetingsAction" type="button" class="chat-more-item chat-more-item-compact" v-on:click="runMeetingsAction">Meetings</button>
            <button type="button" class="chat-more-item chat-more-item-compact" v-on:click="$emit('toggle-search')">Search in chat</button>
            <button type="button" class="chat-more-item chat-more-item-compact" v-on:click="$emit('open-info')">Chat information</button>
            <button type="button" class="chat-more-item" v-bind:aria-label="archived ? 'Unarchive chat' : 'Archive chat'" v-on:click="$emit(archived ? 'unarchive' : 'archive')">{{ archived ? 'Unarchive chat' : 'Archive chat' }}</button>
            <button type="button" class="chat-more-item" aria-label="View members" v-on:click="$emit('open-members')">Members</button>
            <button type="button" class="chat-more-item" aria-label="Clear chat" v-on:click="$emit('delete-chat')">Delete chat</button>
            <button v-if="canAddMembers" type="button" class="chat-more-item" aria-label="Add members" v-on:click="$emit('add-members')">Add members</button>
            <button v-if="canExitGroup" type="button" class="chat-more-item" aria-label="Exit group" v-on:click="$emit('exit-group')">Exit group</button>
            <button v-if="canDeleteGroup" type="button" class="chat-more-item chat-more-item-danger" aria-label="Delete group" v-on:click="$emit('delete-group')">Delete group</button>
            <button type="button" class="chat-more-item" v-bind:aria-label="soundLabel" v-on:click="$emit('toggle-sound')">{{ soundLabel }}</button>
          </span>
        </span>
      </span>
    </span>
    <span v-if="searchOpen" class="chat-search-bar">
      <input
        type="text"
        class="chat-search-input"
        aria-label="Search in loaded messages"
        placeholder="Search in this chat"
        v-bind:value="searchText"
        v-on:input="$emit('update:searchText', $event.target.value)"
        v-on:keydown="onSearchKeydown"
      />
      <span class="chat-search-count">{{ searchCount ? searchIndex + 1 + ' of ' + searchCount : '0 of 0' }}</span>
      <button type="button" class="chat-search-btn" aria-label="Previous match" title="Previous match" v-bind:disabled="searchCount === 0" v-on:click="$emit('search-prev')">↑</button>
      <button type="button" class="chat-search-btn" aria-label="Next match" title="Next match" v-bind:disabled="searchCount === 0" v-on:click="$emit('search-next')">↓</button>
      <button type="button" class="chat-search-btn" aria-label="Close chat search" title="Close chat search" v-on:click="$emit('toggle-search')">×</button>
    </span>
  </header>
</template>

<script>
export default {
  name: 'ChatHeader',
  props: {
    title: {
      type: String,
      default: ''
    },
    avatarText: {
      type: String,
      default: 'M'
    },
    groupType: {
      type: String,
      default: ''
    },
    members: {
      type: Array,
      default: function() {
        return []
      }
    },
    meta: {
      type: String,
      default: ''
    },
    typing: {
      type: Boolean,
      default: false
    },
    soundMuted: {
      type: Boolean,
      default: false
    },
    soundLabel: {
      type: String,
      default: 'Turn message sound off'
    },
    archived: {
      type: Boolean,
      default: false
    },
    canAddMembers: {
      type: Boolean,
      default: false
    },
    canDeleteGroup: {
      type: Boolean,
      default: false
    },
    canExitGroup: {
      type: Boolean,
      default: true
    },
    canStartMeeting: {
      type: Boolean,
      default: false
    },
    canJoinMeeting: {
      type: Boolean,
      default: false
    },
    canOpenMeetings: {
      type: Boolean,
      default: false
    },
    moreOpen: {
      type: Boolean,
      default: false
    },
    searchOpen: {
      type: Boolean,
      default: false
    },
    searchText: {
      type: String,
      default: ''
    },
    searchCount: {
      type: Number,
      default: 0
    },
    searchIndex: {
      type: Number,
      default: 0
    }
  },
  data() {
    return {
      callMenuOpen: false,
      callClickHandler: null
    }
  },
  mounted() {
    var self = this
    this.callClickHandler = function(event) {
      self.onDocumentClick(event)
    }
    document.addEventListener('click', this.callClickHandler)
  },
  beforeUnmount() {
    if (this.callClickHandler) {
      document.removeEventListener('click', this.callClickHandler)
    }
  },
  computed: {
    showVideoAction: function() {
      return Boolean(this.canStartMeeting || this.canJoinMeeting)
    },
    showMeetingsAction: function() {
      return Boolean(this.canOpenMeetings || this.canJoinMeeting || this.canStartMeeting)
    },
    hasMeetingActions: function() {
      return Boolean(this.showVideoAction || this.canStartMeeting || this.showMeetingsAction)
    },
    typeKey: function() {
      var value = String(this.groupType || '').toLowerCase()
      if (value === 'staff') {
        return 'staff'
      }
      if (value === 'class') {
        return 'class'
      }
      if (value === 'custom') {
        return 'custom'
      }
      if (value === 'all') {
        return 'all'
      }
      return 'group'
    },
    typeLabel: function() {
      var value = String(this.groupType || '').toLowerCase()
      if (value === 'staff') {
        return 'Admin & Instructors / Staff'
      }
      if (value === 'class') {
        return 'Class'
      }
      if (value === 'custom') {
        return 'Custom'
      }
      if (value === 'all') {
        return 'All Members'
      }
      return 'Group'
    },
    visibleMembers: function() {
      return this.members.slice(0, 3)
    },
    memberOverflow: function() {
      return Math.max(this.members.length - 3, 0)
    },
    memberTitle: function() {
      var names = []
      var i = 0
      while (i < this.members.length) {
        names.push(this.members[i].display_name || this.members[i].user || '')
        i = i + 1
      }
      return names.join(', ')
    }
  },
  methods: {
    toggleCallMenu() {
      this.callMenuOpen = !this.callMenuOpen
    },
    onSearchKeydown(event) {
      if (!event || event.key !== 'Enter') {
        return
      }
      if (event.isComposing) {
        return
      }
      event.preventDefault()
      if (event.shiftKey) {
        this.$emit('search-prev')
        return
      }
      this.$emit('search-next')
    },
    onDocumentClick(event) {
      if (!this.callMenuOpen || !this.$refs.callMenu) {
        return
      }
      if (!this.$refs.callMenu.contains(event && event.target)) {
        this.callMenuOpen = false
      }
    },
    runVideoAction() {
      this.callMenuOpen = false
      if (this.canStartMeeting) {
        this.$emit('start-video')
        return
      }
      this.$emit('open-meetings')
    },
    runAudioAction() {
      this.callMenuOpen = false
      this.$emit('start-audio')
    },
    runMeetingsAction() {
      this.callMenuOpen = false
      this.$emit('open-meetings')
    },
    memberInitials: function(value) {
      var parts = String(value || '').trim().split(/\s+/)
      var first = parts.length > 0 && parts[0] ? parts[0].charAt(0) : ''
      var second = parts.length > 1 && parts[1] ? parts[1].charAt(0) : ''
      var result = (first + second).toUpperCase()
      return result || '?'
    }
  }
}
</script>

<style scoped>
.chat-header {
  position: relative;
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  flex-wrap: nowrap;
  gap: 10px;
  box-sizing: border-box;
  padding: 10px 14px;
  background: var(--qb-surface, #ffffff);
  border-bottom: 1px solid var(--qb-border, #e2e8f0);
}
.back-btn {
  display: none;
  flex: 0 0 auto;
  width: 40px;
  height: 40px;
  box-sizing: border-box;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-size: 17px;
  cursor: pointer;
}
.chat-avatar {
  position: relative;
  flex: 0 0 40px;
  width: 40px;
  height: 40px;
  box-sizing: border-box;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: none;
  border-radius: 50%;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
  cursor: pointer;
}
.chat-avatar-text {
  font-size: 12px;
  font-weight: 800;
}
.type-badge {
  position: absolute;
  right: -1px;
  bottom: -1px;
  width: 18px;
  height: 18px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #ffffff;
  border-radius: 50%;
  background: #c8499a;
  color: #ffffff;
  box-shadow: 0 2px 5px rgba(200, 73, 154, 0.22);
}
.chat-avatar:focus-visible {
  outline: 2px solid #c8499a;
  outline-offset: 2px;
}
.member-stack {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  padding-left: 6px;
  cursor: pointer;
}
.member-avatar {
  width: 26px;
  height: 26px;
  margin-left: -6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #ffffff;
  border-radius: 50%;
  background: #eee9fb;
  color: var(--qb-primary-text, #453d89);
  font-size: 8px;
  font-weight: 800;
}
html[data-theme="dark"] .member-avatar {
  background: var(--qb-surface-muted, #2a2636);
}
.member-overflow {
  width: 26px;
  height: 26px;
  margin-left: -6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #ffffff;
  border-radius: 50%;
  background: var(--qb-surface-soft, #f8f6ff);
  color: var(--qb-brand-violet, #c8499a);
  font-size: 8px;
  font-weight: 800;
}
.chat-header-info {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.chat-title {
  font-size: 14px;
  font-weight: 800;
  color: var(--qb-text, #1f2937);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.chat-meta {
  margin-top: 2px;
  font-size: 10px;
  color: var(--qb-muted, #64748b);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.chat-meta-typing {
  color: var(--qb-primary-text, #453d89);
  font-weight: 700;
}
.chat-meta-dots {
  display: inline-flex;
  align-items: flex-end;
  gap: 3px;
  margin-left: 6px;
}
.chat-meta-dots span {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--qb-brand-violet, #c8499a);
  animation: message-typing-dot 1.2s infinite ease-in-out;
}
.chat-meta-dots span:nth-child(2) {
  animation-delay: 0.16s;
}
.chat-meta-dots span:nth-child(3) {
  animation-delay: 0.32s;
}
@media (prefers-reduced-motion: reduce) {
  .chat-meta-dots span {
    animation: none;
    opacity: 1;
    transform: none;
  }
}
.chat-header-actions {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
}
.chat-action-group {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 3px;
  border: 1px solid #ebe6f7;
  border-radius: 999px;
  background: var(--qb-surface-soft, #faf9fe);
}
.round-icon-btn {
  position: relative;
  width: 40px;
  height: 40px;
  flex: 0 0 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  cursor: pointer;
}
.round-icon-btn::before {
  content: '';
  position: absolute;
  inset: -3px;
  border-radius: 999px;
}
.round-icon-btn:hover,
.round-icon-btn:focus-visible {
  background: var(--qb-surface-soft, #f8f6ff);
  border-color: var(--qb-border-accent, #f0dce8);
  outline: none;
}
.round-icon-btn-active {
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
  border-color: transparent;
}
html[data-theme="dark"] .round-icon-btn-active {
  background: linear-gradient(105deg, #5b4aa8, #b04a99);
}
.round-icon-btn:focus-visible,
.chat-search-btn:focus-visible,
.chat-search-input:focus-visible,
.chat-more-item:focus-visible,
.chat-call-compact-btn:focus-visible,
.back-btn:focus-visible {
  outline: 2px solid #c8499a;
  outline-offset: 2px;
}
.chat-call {
  position: relative;
  display: inline-flex;
  align-items: center;
}
.chat-call-compact {
  position: relative;
  display: none;
  align-items: center;
}
.chat-call-compact-btn {
  min-height: 38px;
  box-sizing: border-box;
  padding: 0 12px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-family: inherit;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
}
.chat-call-menu {
  position: absolute;
  z-index: 22;
  top: 44px;
  left: 0;
  min-width: 150px;
  box-sizing: border-box;
  padding: 5px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 10px 24px rgba(200, 73, 154, 0.14);
}
.chat-call-menu button {
  display: block;
  width: 100%;
  box-sizing: border-box;
  padding: 8px 10px;
  border: none;
  border-radius: 8px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-text, #1f2937);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  text-align: left;
  cursor: pointer;
}
.chat-call-menu button:hover,
.chat-call-menu button:focus-visible {
  background: var(--qb-surface-soft, #f8f6ff);
  color: var(--qb-primary-text, #453d89);
}
.chat-more {
  position: relative;
  display: inline-flex;
}
.chat-more-menu {
  position: absolute;
  z-index: 20;
  top: 44px;
  right: 0;
  min-width: 170px;
  max-height: min(360px, calc(100dvh - 70px));
  box-sizing: border-box;
  padding: 5px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 10px 24px rgba(200, 73, 154, 0.14);
  overflow-y: auto;
  overflow-x: hidden;
}
.chat-more-item {
  display: block;
  width: 100%;
  box-sizing: border-box;
  padding: 8px 10px;
  border: none;
  border-radius: 8px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-text, #1f2937);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  text-align: left;
  cursor: pointer;
}
.chat-more-item:hover {
  background: var(--qb-surface-soft, #f8f6ff);
  color: var(--qb-primary-text, #453d89);
}
.chat-more-item-danger {
  color: #b42318;
}
.chat-more-item-danger:hover {
  background: var(--qb-danger-soft, #fff1f0);
  color: #b42318;
}
.chat-search-bar {
  flex: 1 1 100%;
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  box-sizing: border-box;
  animation: chat-search-in 180ms ease-out;
}
@keyframes chat-search-in {
  from {
    opacity: 0;
    transform: translateY(-6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.chat-search-input {
  flex: 1 1 auto;
  min-width: 0;
  height: 34px;
  box-sizing: border-box;
  padding: 0 10px;
  border: 1px solid var(--qb-border-strong, #d7deea);
  border-radius: 999px;
  background: var(--qb-surface-soft, #fcfbff);
  color: var(--qb-text, #1f2937);
  font-family: inherit;
  font-size: 12px;
  outline: none;
}
.chat-search-input:focus {
  border-color: #c8499a;
}
.chat-search-count {
  flex: 0 1 auto;
  min-width: 0;
  color: var(--qb-muted, #64748b);
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.chat-search-btn {
  flex: 0 0 auto;
  width: 40px;
  height: 40px;
  min-width: 40px;
  min-height: 40px;
  box-sizing: border-box;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-size: 14px;
  cursor: pointer;
}
.chat-search-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.msg-match {
  background: #f3e9ff;
  border-radius: 4px;
  box-shadow: 0 0 0 2px #f3e9ff;
}
.msg-match-current {
  background: #e7d5ff;
  box-shadow: 0 0 0 2px #c8499a;
}
html[data-theme="dark"] .msg-match {
  background: var(--qb-surface-muted, #2a2636);
  box-shadow: 0 0 0 2px var(--qb-surface-muted, #2a2636);
}
html[data-theme="dark"] .msg-match-current {
  background: var(--qb-surface-muted, #2a2636);
  box-shadow: 0 0 0 2px #c8499a;
}
@media (max-width: 768px) {
  .back-btn {
    display: inline-flex;
    width: 40px;
    height: 40px;
    flex-basis: 40px;
  }
  .chat-header {
    height: 60px;
    padding: 8px 10px;
    gap: 8px;
  }
  .member-stack {
    display: none;
  }
  .chat-header-actions {
    gap: 4px;
  }
  .round-icon-btn {
    width: 40px;
    height: 40px;
    flex-basis: 40px;
  }
  .chat-search-bar {
    position: absolute;
    left: 8px;
    right: 8px;
    top: 8px;
    z-index: 5;
    min-height: 44px;
    max-width: calc(100vw - 16px);
    padding: 0 8px;
    flex-wrap: wrap;
    border: 1px solid var(--qb-border, #e2e8f0);
    border-radius: 14px;
    background: var(--qb-surface, #ffffff);
    box-shadow: 0 8px 20px rgba(200, 73, 154, 0.14);
  }
  .chat-search-input {
    flex: 1 1 100%;
  }
}
@media (max-width: 320px) {
  .chat-search-bar {
    gap: 4px;
    padding: 0 4px;
    max-width: calc(100vw - 8px);
  }
}
.chat-more-item-compact {
  display: none;
}
@media (max-width: 480px) {
  .chat-avatar {
    display: none;
  }
  .chat-call,
  .chat-search-toggle,
  .chat-info-toggle {
    display: none;
  }
  .chat-more-item-compact {
    display: block;
  }
  .chat-call-desktop {
    display: none;
  }
  .chat-call-compact {
    display: none;
  }
  .chat-call-compact-btn {
    min-height: 40px;
    padding: 0 9px;
  }
}
@media (max-width: 360px) {
  .chat-header {
    gap: 5px;
    padding-left: 8px;
    padding-right: 8px;
  }
  .chat-header-actions {
    gap: 2px;
  }
  .chat-action-group {
    padding: 2px;
    gap: 0;
  }
  .round-icon-btn {
    width: 40px;
    height: 40px;
    flex-basis: 40px;
  }
  .chat-search-count {
    font-size: 9px;
  }
}
</style>
