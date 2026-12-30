<template>
  <div class="meeting-layer">
    <div class="meeting-header">
      <button type="button" class="meeting-back" aria-label="Back to chat information" v-on:click="$emit('back')">
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </button>
      <span class="meeting-title">Meetings</span>
    </div>
    <div class="meeting-scroll">
      <div v-if="canStart || canSchedule" class="meeting-start-box">
        <span class="meeting-start-label">Start now</span>
        <div class="meeting-start-actions">
          <button type="button" class="meeting-start-btn" v-if="canStart" v-bind:disabled="busy" v-on:click="startMeeting('Video')">
            <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M16 10l5-3v10l-5-3z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
            <span>Video</span>
          </button>
          <button type="button" class="meeting-start-btn" v-if="canStart" v-bind:disabled="busy" v-on:click="startMeeting('Audio')">
            <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M6.5 4.5l3 4-1.8 2.2c.9 1.9 2.7 3.7 4.6 4.6l2.2-1.8 4 3-1 3.2c-.3.9-1.2 1.4-2.1 1.2C9.7 20 4 14.3 3.3 7.6c-.2-.9.3-1.8 1.2-2.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
            <span>Audio</span>
          </button>
          <button type="button" class="meeting-schedule-btn" v-if="canSchedule" v-bind:disabled="busy" v-on:click="$emit('schedule')">Schedule</button>
        </div>
      </div>
      <div v-if="canChangePolicy" class="meeting-policy-box">
        <span class="meeting-policy-label">Who can start meetings</span>
        <div class="meeting-policy-options">
          <button
            type="button"
            class="meeting-policy-btn"
            v-bind:class="policy === 'group_admins' ? 'meeting-policy-btn-active' : ''"
            v-bind:disabled="busy"
            v-on:click="setPolicy('group_admins')"
          >Group admins only</button>
          <button
            type="button"
            class="meeting-policy-btn"
            v-bind:class="policy === 'all_members' ? 'meeting-policy-btn-active' : ''"
            v-bind:disabled="busy"
            v-on:click="setPolicy('all_members')"
          >All members</button>
        </div>
      </div>
      <div class="meeting-section" v-for="section in sections" v-bind:key="section.key">
        <div class="meeting-section-head">
          <span>{{ section.label }}</span>
          <span class="meeting-section-count">{{ section.rows.length }}</span>
        </div>
        <div v-if="section.rows.length === 0" class="meeting-empty">{{ section.empty }}</div>
        <div class="meeting-card" v-for="meeting in section.rows" v-bind:key="meeting.name">
          <span v-bind:class="meetingIconClass(meeting)" class="meeting-icon" aria-hidden="true">
            <svg v-if="meetingTypeLabel(meeting) === 'Audio meeting'" viewBox="0 0 24 24" width="16" height="16"><path d="M6.5 4.5l3 4-1.8 2.2c.9 1.9 2.7 3.7 4.6 4.6l2.2-1.8 4 3-1 3.2c-.3.9-1.2 1.4-2.1 1.2C9.7 20 4 14.3 3.3 7.6c-.2-.9.3-1.8 1.2-2.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
            <svg v-else viewBox="0 0 24 24" width="16" height="16"><rect x="3" y="6" width="13" height="12" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M16 10l5-3v10l-5-3z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </span>
          <span class="meeting-copy">
            <span class="meeting-card-top">
              <span class="meeting-card-title">{{ meeting.title || 'Meeting' }}</span>
              <span v-bind:class="statusClass(meeting)" class="meeting-status">{{ statusLabel(meeting) }}</span>
            </span>
            <span class="meeting-meta">{{ meetingTypeLabel(meeting) }}<span v-if="timeLabel(meeting)"> · {{ timeLabel(meeting) }}</span></span>
            <span v-if="meeting.organiser_name || meeting.organiser" class="meeting-organiser">by {{ meeting.organiser_name || meeting.organiser }}</span>
            <span v-if="meeting.status_note" class="meeting-note">{{ meeting.status_note }}</span>
          </span>
          <span class="meeting-card-actions">
            <button type="button" class="meeting-action-btn meeting-action-join" v-if="meeting.can_join" v-bind:disabled="busy" v-on:click="$emit('join', meeting)">Join</button>
            <button type="button" class="meeting-action-btn" v-if="meeting.can_end" v-bind:disabled="busy" v-on:click="$emit('end', meeting)">End</button>
            <button type="button" class="meeting-action-btn meeting-action-cancel" v-if="meeting.can_cancel && !meeting.can_end" v-bind:disabled="busy" v-on:click="cancelMeeting($event, meeting)">Cancel</button>
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'MeetingPanel',
  props: {
    group: {
      type: String,
      default: ''
    },
    groupName: {
      type: String,
      default: ''
    },
    meetings: {
      type: Array,
      default: function() {
        return []
      }
    },
    policy: {
      type: String,
      default: 'group_admins'
    },
    canStart: {
      type: Boolean,
      default: false
    },
    canSchedule: {
      type: Boolean,
      default: false
    },
    canChangePolicy: {
      type: Boolean,
      default: false
    },
    busy: {
      type: Boolean,
      default: false
    }
  },
  computed: {
    upcomingMeetings() {
      var list = []
      var i = 0
      while (i < this.meetings.length) {
        if (this.statusKey(this.meetings[i]) === 'scheduled') {
          list.push(this.meetings[i])
        }
        i = i + 1
      }
      return this.sortedMeetings(list)
    },
    liveMeetings() {
      var list = []
      var i = 0
      while (i < this.meetings.length) {
        if (this.statusKey(this.meetings[i]) === 'live') {
          list.push(this.meetings[i])
        }
        i = i + 1
      }
      return this.sortedMeetings(list)
    },
    pastMeetings() {
      var list = []
      var i = 0
      while (i < this.meetings.length) {
        var key = this.statusKey(this.meetings[i])
        if (key !== 'scheduled' && key !== 'live') {
          list.push(this.meetings[i])
        }
        i = i + 1
      }
      return this.sortedMeetings(list)
    },
    sections() {
      return [
        { key: 'upcoming', label: 'Upcoming', empty: 'No upcoming meetings.', rows: this.upcomingMeetings },
        { key: 'live', label: 'Live', empty: 'No live meetings.', rows: this.liveMeetings },
        { key: 'past', label: 'Past', empty: 'No past meetings.', rows: this.pastMeetings }
      ]
    }
  },
  methods: {
    sortedMeetings(rows) {
      var list = rows.slice()
      var self = this
      list.sort(function(a, b) {
        var av = self.sortValue(a)
        var bv = self.sortValue(b)
        if (av > bv) {
          return -1
        }
        if (av < bv) {
          return 1
        }
        return 0
      })
      return list
    },
    sortValue(meeting) {
      return String(meeting && (meeting.started_at || meeting.scheduled_start || meeting.creation) || '').replace(/[-: ]/g, '')
    },
    statusKey(meeting) {
      var status = String(meeting && meeting.status || '').toLowerCase()
      if (!status) {
        return 'scheduled'
      }
      return status
    },
    statusLabel(meeting) {
      var status = String(meeting && meeting.status || '')
      if (!status) {
        return 'Scheduled'
      }
      if (status === 'Ended' && meeting && meeting.duration_label) {
        return 'Ended · ' + meeting.duration_label
      }
      return status
    },
    statusClass(meeting) {
      return 'meeting-status-' + this.statusKey(meeting)
    },
    meetingTypeLabel(meeting) {
      var value = String(meeting && meeting.meeting_type || '').toLowerCase()
      if (value === 'audio') {
        return 'Audio meeting'
      }
      return 'Video meeting'
    },
    meetingIconClass(meeting) {
      if (this.meetingTypeLabel(meeting) === 'Audio meeting') {
        return 'meeting-icon meeting-icon-audio'
      }
      return 'meeting-icon meeting-icon-video'
    },
    parseDateParts(value) {
      var text = String(value || '')
      var match = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?/.exec(text)
      if (!match) {
        return null
      }
      return {
        year: match[1],
        month: Number(match[2]),
        day: match[3],
        hours: match[4] || '00',
        minutes: match[5] || '00'
      }
    },
    timeOnly(value) {
      var parts = this.parseDateParts(value)
      if (!parts) {
        return ''
      }
      return parts.hours + ':' + parts.minutes
    },
    dateLabel(value) {
      var parts = this.parseDateParts(value)
      if (!parts) {
        return ''
      }
      var months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
      var month = months[parts.month - 1] || ''
      return parts.day + ' ' + month + ' ' + parts.year + ' · ' + parts.hours + ':' + parts.minutes
    },
    timeLabel(meeting) {
      if (!meeting) {
        return ''
      }
      var start = meeting.started_at || meeting.scheduled_start
      var end = meeting.scheduled_end
      var startText = this.dateLabel(start)
      if (!startText) {
        return ''
      }
      var endText = this.timeOnly(end)
      if (!endText) {
        return startText
      }
      return startText + ' – ' + endText
    },
    startMeeting(type) {
      if (this.busy || !this.canStart || (type !== 'Video' && type !== 'Audio')) {
        return
      }
      this.$emit('start', type)
    },
    cancelMeeting(event, meeting) {
      if (event) {
        if (event.preventDefault) event.preventDefault()
        if (event.stopPropagation) event.stopPropagation()
      }
      if (this.busy || !meeting || meeting.can_cancel !== true) {
        return
      }
      this.$emit('cancel', meeting)
    },
    setPolicy(value) {
      if (this.busy || !this.canChangePolicy || (value !== 'group_admins' && value !== 'all_members')) {
        return
      }
      if (value === this.policy) {
        return
      }
      this.$emit('policy', value)
    }
  }
}
</script>

<style scoped>
.meeting-layer {
  position: absolute;
  z-index: 5;
  inset: 0;
  display: flex;
  flex-direction: column;
  background: var(--qb-surface, #ffffff);
}
.meeting-header {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 58px;
  padding: calc(10px + env(safe-area-inset-top)) 12px 10px 12px;
  box-sizing: border-box;
  border-bottom: 1px solid #f1edf9;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-back {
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
.meeting-title {
  font-size: 15px;
  font-weight: 700;
}
.meeting-scroll {
  flex: 1 1 auto;
  overflow-y: auto;
  padding: 14px 14px 24px 14px;
}
.meeting-start-box,
.meeting-policy-box {
  margin-bottom: 12px;
  padding: 10px 11px;
  border-radius: 14px;
  background: #f7f4ff;
}
html[data-theme="dark"] .meeting-policy-box {
  background: var(--qb-surface-muted, #2a2636);
}
.meeting-start-label,
.meeting-policy-label {
  display: block;
  margin-bottom: 8px;
  color: #5e5589;
  font-size: 11px;
  font-weight: 800;
}
.meeting-start-actions,
.meeting-policy-options {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.meeting-start-btn,
.meeting-schedule-btn,
.meeting-policy-btn {
  min-height: 34px;
  box-sizing: border-box;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 6px 11px;
  border: 1px solid #ded6f6;
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-family: inherit;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
}
.meeting-start-btn,
.meeting-schedule-btn {
  border-color: transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-policy-btn-active {
  border-color: transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-start-btn:disabled,
.meeting-schedule-btn:disabled,
.meeting-policy-btn:disabled,
.meeting-action-btn:disabled {
  opacity: 0.55;
  cursor: default;
}
.meeting-section {
  margin-top: 14px;
}
.meeting-section-head {
  display: flex;
  align-items: center;
  gap: 7px;
  margin: 12px 0 8px 0;
  color: #6a628c;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.meeting-section-count {
  min-width: 18px;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--qb-surface-soft, #fdf2f8);
  color: var(--qb-primary-text, #453d89);
  font-size: 9px;
  letter-spacing: 0;
  text-align: center;
}
.meeting-empty {
  padding: 8px 2px;
  color: var(--qb-muted, #8a83aa);
  font-size: 12px;
}
.meeting-card {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-bottom: 8px;
  padding: 10px;
  border-radius: 14px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 4px 14px rgba(200, 73, 154, 0.08);
}
.meeting-icon {
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: var(--qb-surface-soft, #fdf2f8);
  color: #c8499a;
}
.meeting-icon-audio {
  background: #e5f7f6;
  color: #0e8f8d;
}
html[data-theme="dark"] .meeting-icon-audio {
  background: rgba(14, 163, 164, 0.12);
}
.meeting-copy {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.meeting-card-top {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  min-width: 0;
}
.meeting-card-title {
  flex: 1 1 auto;
  min-width: 0;
  color: #322d52;
  font-size: 13px;
  font-weight: 700;
  line-height: 1.35;
  word-break: break-word;
}
.meeting-status {
  flex: 0 0 auto;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--qb-surface-soft, #fdf2f8);
  color: #c8499a;
  font-size: 9px;
  font-weight: 800;
}
.meeting-status-live {
  background: #e5f7f6;
  color: #0e8f8d;
}
.meeting-status-ended {
  background: #f1f4f9;
  color: var(--qb-muted, #64748b);
}
html[data-theme="dark"] .meeting-status-live {
  background: rgba(14, 163, 164, 0.12);
}
html[data-theme="dark"] .meeting-status-ended {
  background: var(--qb-surface-muted, #2a2636);
}
.meeting-status-cancelled {
  background: var(--qb-danger-soft, #fff1f0);
  color: #b42318;
}
.meeting-meta,
.meeting-organiser,
.meeting-note {
  color: var(--qb-muted, #8a83aa);
  font-size: 10px;
  line-height: 1.4;
  word-break: break-word;
}
.meeting-note {
  color: #c8499a;
}
.meeting-card-actions {
  flex: 0 0 auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 5px;
  max-width: 96px;
}
.meeting-action-btn {
  min-height: 28px;
  box-sizing: border-box;
  padding: 4px 9px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-family: inherit;
  font-size: 10px;
  font-weight: 800;
  cursor: pointer;
}
.meeting-action-join {
  border-color: transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-action-cancel {
  color: #b42318;
}
.meeting-back:focus-visible,
.meeting-start-btn:focus-visible,
.meeting-schedule-btn:focus-visible,
.meeting-policy-btn:focus-visible,
.meeting-action-btn:focus-visible {
  outline: 2px solid #c8499a;
  outline-offset: 2px;
}
@media (max-width: 375px) {
  .meeting-scroll {
    padding: 12px 10px 20px 10px;
  }
  .meeting-card {
    flex-wrap: wrap;
  }
  .meeting-card-actions {
    max-width: 100%;
    margin-left: 43px;
    justify-content: flex-start;
  }
}

html[data-theme="dark"] .meeting-card,
html[data-theme="dark"] .meeting-start-box,
html[data-theme="dark"] .meeting-policy-box,
html[data-theme="dark"] .info-shell,
html[data-theme="dark"] .info-panel,
html[data-theme="dark"] .members-panel,
html[data-theme="dark"] .panel-card,
html[data-theme="dark"] .group-admin-card {
  background: var(--qb-surface, #17151f) !important;
  border-color: var(--qb-border, #2d2938) !important;
  color: var(--qb-text, #f8f6fc) !important;
}
html[data-theme="dark"] .meeting-title,
html[data-theme="dark"] .meeting-card-title,
html[data-theme="dark"] .meeting-meta,
html[data-theme="dark"] .meeting-organiser,
html[data-theme="dark"] .meeting-note,
html[data-theme="dark"] .meeting-section-head,
html[data-theme="dark"] .meeting-empty,
html[data-theme="dark"] .member-name,
html[data-theme="dark"] .member-role,
html[data-theme="dark"] .section-title,
html[data-theme="dark"] .panel-title,
html[data-theme="dark"] .info-name,
html[data-theme="dark"] .info-sub {
  color: var(--qb-text, #f8f6fc) !important;
}
html[data-theme="dark"] .meeting-open-btn,
html[data-theme="dark"] .meeting-action-btn,
html[data-theme="dark"] .meeting-schedule-btn,
html[data-theme="dark"] .meeting-policy-btn {
  background: #2a2230 !important;
  color: #f2c6df !important;
  border-color: #5a3a52 !important;
}
html[data-theme="dark"] .meeting-status {
  background: rgba(200,73,154,0.16) !important;
  color: #f2c6df !important;
  border-color: rgba(200,73,154,0.28) !important;
}

</style>
