<template>
  <div class="meeting-dialog-layer" role="dialog" aria-modal="true" aria-label="Schedule a meeting">
    <button type="button" class="meeting-dialog-backdrop" aria-label="Close schedule meeting dialog" v-on:click="cancel"></button>
    <section class="meeting-dialog-modal" role="document">
      <div class="meeting-dialog-head">
        <span class="meeting-dialog-heading">
          <span class="meeting-dialog-title">Schedule meeting</span>
          <span class="meeting-dialog-subtitle">Pick a time and how people will join.</span>
        </span>
        <button type="button" class="meeting-dialog-close" aria-label="Close schedule meeting dialog" v-on:click="cancel">×</button>
      </div>
      <div class="meeting-dialog-scroll">
        <label class="meeting-dialog-field">
          <span>Title</span>
          <input
            type="text"
            ref="titleInput"
            class="meeting-dialog-input"
            v-model="title"
            maxlength="100"
            placeholder="Meeting title"
            aria-label="Meeting title"
            autocomplete="off"
            v-on:input="clearError"
          />
          <span class="meeting-dialog-count">{{ title.length }}/100</span>
        </label>
        <div class="meeting-dialog-section">
          <span class="meeting-dialog-label">Meeting type</span>
          <div class="meeting-dialog-options">
            <button
              type="button"
              class="meeting-dialog-option"
              v-bind:class="meetingType === option ? 'meeting-dialog-option-active' : ''"
              v-for="option in types"
              v-bind:key="option"
              v-on:click="setType(option)"
            >{{ option }}</button>
          </div>
        </div>
        <div class="meeting-dialog-section">
          <span class="meeting-dialog-label">Provider</span>
          <div class="meeting-dialog-options">
            <button
              type="button"
              class="meeting-dialog-option"
              v-bind:class="provider === option ? 'meeting-dialog-option-active' : ''"
              v-for="option in providers"
              v-bind:key="option"
              v-on:click="setProvider(option)"
            >{{ option }}</button>
          </div>
        </div>
        <label v-if="provider === 'External link'" class="meeting-dialog-field">
          <span>External URL</span>
          <input
            type="url"
            class="meeting-dialog-input"
            v-model="externalUrl"
            placeholder="https://meet.google.com/..."
            aria-label="External meeting URL"
            autocomplete="off"
            v-on:input="clearError"
          />
          <span class="meeting-dialog-hint">Use meet.google.com, zoom.us or Microsoft Teams.</span>
        </label>
        <label class="meeting-dialog-field">
          <span>Starts at</span>
          <input
            type="datetime-local"
            class="meeting-dialog-input"
            v-model="scheduledStart"
            aria-label="Meeting start date and time"
            v-on:input="clearError"
          />
        </label>
        <label class="meeting-dialog-field">
          <span>Duration</span>
          <select class="meeting-dialog-input" v-model.number="durationMinutes" aria-label="Meeting duration" v-on:change="clearError">
            <option v-for="duration in durations" v-bind:key="duration" v-bind:value="duration">{{ duration }} minutes</option>
          </select>
        </label>
        <label class="meeting-dialog-field">
          <span>Description (optional)</span>
          <textarea
            class="meeting-dialog-textarea"
            v-model="description"
            rows="2"
            maxlength="500"
            placeholder="Add an agenda or notes"
            aria-label="Meeting description"
          ></textarea>
          <span class="meeting-dialog-count meeting-dialog-count-bottom">{{ description.length }}/500</span>
        </label>
        <div v-if="error || localError" class="meeting-dialog-error">{{ error || localError }}</div>
      </div>
      <div class="meeting-dialog-actions">
        <button type="button" class="meeting-dialog-cancel" v-on:click="cancel">Cancel</button>
        <button type="button" class="meeting-dialog-submit" v-bind:disabled="busy" v-on:click="submit">{{ busy ? 'Scheduling...' : 'Schedule' }}</button>
      </div>
    </section>
  </div>
</template>

<script>
export default {
  name: 'MeetingScheduleDialog',
  props: {
    group: {
      type: String,
      default: ''
    },
    groupName: {
      type: String,
      default: ''
    },
    busy: {
      type: Boolean,
      default: false
    },
    error: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      title: '',
      meetingType: 'Video',
      provider: 'Jitsi',
      externalUrl: '',
      scheduledStart: '',
      durationMinutes: 30,
      description: '',
      localError: '',
      previousFocus: null,
      types: ['Video', 'Audio'],
      providers: ['Jitsi', 'External link'],
      durations: [15, 30, 45, 60, 90, 120, 180, 240]
    }
  },
  mounted() {
    var self = this
    this.previousFocus = document.activeElement
    this.title = String(this.groupName || this.group || 'Group').trim() + ' meeting'
    if (this.title.length > 100) {
      this.title = this.title.substring(0, 100)
    }
    this.$nextTick(function() {
      if (self.$refs.titleInput && self.$refs.titleInput.focus) {
        self.$refs.titleInput.focus()
      }
    })
  },
  beforeUnmount() {
    if (this.previousFocus && this.previousFocus.focus) {
      this.previousFocus.focus()
    }
  },
  methods: {
    clearError() {
      this.localError = ''
    },
    setType(value) {
      this.meetingType = value
      this.clearError()
    },
    setProvider(value) {
      this.provider = value
      this.clearError()
    },
    externalUrlError() {
      var value = String(this.externalUrl || '').trim()
      if (!value) {
        return 'Enter an external meeting URL.'
      }
      if (value.substring(0, 8) !== 'https://') {
        return 'External URL must start with https://.'
      }
      var anchor = document.createElement('a')
      anchor.href = value
      var protocol = String(anchor.protocol || '').toLowerCase()
      var host = String(anchor.hostname || '').toLowerCase()
      var allowed = host === 'meet.google.com' || host === 'zoom.us' || host === 'teams.microsoft.com' || host === 'teams.live.com'
      if (!allowed && host.length > 7 && host.substring(host.length - 7) === '.zoom.us') {
        allowed = true
      }
      if (protocol !== 'https:') {
        return 'External URL must use https.'
      }
      if (!allowed) {
        return 'Use meet.google.com, zoom.us or Microsoft Teams.'
      }
      return ''
    },
    submit() {
      if (this.busy) {
        return
      }
      var title = String(this.title || '').trim()
      if (!title) {
        this.localError = 'Enter a meeting title.'
        return
      }
      if (title.length > 100) {
        this.localError = 'Title must be 100 characters or fewer.'
        return
      }
      var duration = Number(this.durationMinutes)
      if (!duration || duration < 15 || duration > 240) {
        this.localError = 'Choose a duration between 15 and 240 minutes.'
        return
      }
      var startValue = String(this.scheduledStart || '')
      if (!startValue) {
        this.localError = 'Choose a start date and time.'
        return
      }
      var start = new Date(startValue)
      if (isNaN(start.getTime())) {
        this.localError = 'Choose a valid start date and time.'
        return
      }
      var now = new Date()
      if (start.getTime() < now.getTime() - 60000) {
        this.localError = 'Choose a time in the future.'
        return
      }
      var limit = new Date()
      limit.setDate(limit.getDate() + 90)
      if (start.getTime() > limit.getTime()) {
        this.localError = 'Meetings can be scheduled up to 90 days ahead.'
        return
      }
      if (this.provider === 'External link') {
        var urlError = this.externalUrlError()
        if (urlError) {
          this.localError = urlError
          return
        }
      }
      var scheduled = startValue.replace('T', ' ')
      if (scheduled.length === 16) {
        scheduled = scheduled + ':00'
      }
      var payload = {
        group: this.group,
        title: title,
        meeting_type: this.meetingType,
        provider: this.provider,
        scheduled_start: scheduled,
        duration_minutes: duration,
        description: String(this.description || '').trim()
      }
      if (this.provider === 'External link') {
        payload.external_url = String(this.externalUrl || '').trim()
      }
      this.localError = ''
      this.$emit('submit', payload)
    },
    cancel() {
      if (this.busy) {
        return
      }
      this.$emit('cancel')
    }
  }
}
</script>

<style scoped>
.meeting-dialog-layer {
  position: fixed;
  z-index: 58000;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  box-sizing: border-box;
}
.meeting-dialog-backdrop {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  border: none;
  padding: 0;
  margin: 0;
  background: rgba(30, 27, 55, 0.42);
  cursor: pointer;
}
.meeting-dialog-modal {
  position: relative;
  z-index: 1;
  width: min(460px, 100%);
  max-height: calc(100dvh - 32px);
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
  border: 1px solid var(--qb-border, #e7dff8);
  border-radius: 16px;
  background: var(--qb-surface, #ffffff);
  box-shadow: 0 18px 48px rgba(200, 73, 154, 0.24);
}
.meeting-dialog-head {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 14px 16px 12px;
  border-bottom: 1px solid #eee9f8;
  background: linear-gradient(105deg, #f8f6ff, #fff7fc);
}
.meeting-dialog-heading {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.meeting-dialog-title {
  color: var(--qb-text, #1f2937);
  font-size: 16px;
  font-weight: 800;
}
.meeting-dialog-subtitle {
  margin-top: 2px;
  color: var(--qb-muted, #64748b);
  font-size: 10px;
  font-weight: 600;
}
.meeting-dialog-scroll {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 14px 16px;
}
.meeting-dialog-close {
  flex: 0 0 auto;
  width: 30px;
  height: 30px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-primary-text, #453d89);
  font-size: 18px;
  cursor: pointer;
}
.meeting-dialog-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  position: relative;
  margin-bottom: 12px;
  color: var(--qb-text-soft, #475569);
  font-size: 11px;
  font-weight: 800;
}
.meeting-dialog-input,
.meeting-dialog-textarea {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid var(--qb-border-strong, #d7deea);
  border-radius: 9px;
  outline: none;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-text, #1f2937);
  font-family: inherit;
  font-size: 12px;
}
.meeting-dialog-input {
  height: 38px;
  padding: 0 44px 0 10px;
}
.meeting-dialog-textarea {
  padding: 8px 10px;
  resize: vertical;
}
.meeting-dialog-input:focus,
.meeting-dialog-textarea:focus {
  border-color: #c8499a;
}
.meeting-dialog-count {
  position: absolute;
  right: 10px;
  top: 25px;
  color: var(--qb-muted, #94a3b8);
  font-size: 10px;
  font-weight: 700;
}
.meeting-dialog-count-bottom {
  top: auto;
  bottom: 7px;
}
.meeting-dialog-hint {
  color: var(--qb-muted, #7b718f);
  font-size: 10px;
  font-weight: 600;
}
.meeting-dialog-section {
  margin-bottom: 12px;
}
.meeting-dialog-label {
  display: block;
  margin-bottom: 6px;
  color: var(--qb-text-soft, #475569);
  font-size: 11px;
  font-weight: 800;
}
.meeting-dialog-options {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.meeting-dialog-option {
  min-height: 34px;
  box-sizing: border-box;
  padding: 6px 12px;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 999px;
  background: var(--qb-surface, #ffffff);
  color: var(--qb-text-soft, #475569);
  font-family: inherit;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
}
.meeting-dialog-option-active {
  border-color: transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-dialog-error {
  margin-top: 4px;
  padding: 7px 9px;
  border-radius: 8px;
  background: var(--qb-danger-soft, #fff1f0);
  color: #b42318;
  font-size: 11px;
  line-height: 1.4;
  word-break: break-word;
}
.meeting-dialog-actions {
  flex: 0 0 auto;
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid #eee9f8;
  background: var(--qb-surface, #ffffff);
}
.meeting-dialog-cancel,
.meeting-dialog-submit {
  min-height: 34px;
  box-sizing: border-box;
  padding: 7px 13px;
  border-radius: 999px;
  font-family: inherit;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
}
.meeting-dialog-cancel {
  border: 1px solid var(--qb-border-strong, #d7deea);
  background: var(--qb-surface, #ffffff);
  color: var(--qb-text-soft, #475569);
}
.meeting-dialog-submit {
  border: 1px solid transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
  color: #ffffff;
}
.meeting-dialog-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.meeting-dialog-close:focus-visible,
.meeting-dialog-input:focus-visible,
.meeting-dialog-textarea:focus-visible,
.meeting-dialog-option:focus-visible,
.meeting-dialog-cancel:focus-visible,
.meeting-dialog-submit:focus-visible {
  outline: 2px solid #c8499a;
  outline-offset: 2px;
}
@media (max-width: 768px) {
  .meeting-dialog-layer {
    align-items: flex-end;
    padding: 0;
  }
  .meeting-dialog-modal {
    width: 100%;
    max-height: calc(100dvh - 20px);
    border-radius: 18px 18px 0 0;
    border-bottom: none;
  }
  .meeting-dialog-head {
    padding: 14px 14px 12px;
  }
  .meeting-dialog-scroll {
    padding: 12px 14px;
  }
  .meeting-dialog-actions {
    padding: 10px 14px calc(10px + env(safe-area-inset-bottom));
  }
}
@media (max-width: 375px) {
  .meeting-dialog-layer {
    padding: 8px;
  }
  .meeting-dialog-modal {
    max-height: calc(100dvh - 16px);
  }
  .meeting-dialog-option {
    padding: 6px 10px;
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
