<template>
  <div class="message-rich">
    <div v-if="message.message_type === 'sticker'" class="sticker-wrap">
      <span class="sticker-emoji">
        <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
      </span>
      <ChatLinkCard v-if="firstLink(message.message_text) && !this.searchTerm" v-bind:url="firstLink(message.message_text)" />
    </div>

    <div v-else-if="message.message_type === 'image' && message.attachment" class="media-wrap">
      <div class="media-card">
        <button type="button" class="image-button" v-bind:aria-label="'View image ' + message.attachment.file_name" v-on:click="viewImage">
          <img class="message-image" loading="lazy" v-bind:src="message.attachment.preview_url" v-bind:alt="message.attachment.file_name" />
        </button>
        <span v-if="time" class="media-time">{{ time }}</span>
      </div>
      <div class="rich-caption" v-if="message.message_text">
        <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
        <ChatLinkCard v-if="firstLink(message.message_text) && !this.searchTerm" v-bind:url="firstLink(message.message_text)" />
      </div>
    </div>

    <div v-else-if="message.message_type === 'video' && message.attachment" class="media-wrap">
      <div class="media-card">
        <video ref="videoEl" class="message-video" controls playsinline preload="none" v-bind:src="message.attachment.preview_url"></video>
        <button type="button" class="video-play" aria-label="Play video" title="Play video" v-on:click="playVideo">
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M9 7l9 5-9 5z" fill="currentColor"/></svg>
        </button>
        <span v-if="time" class="media-time">{{ time }}</span>
      </div>
      <div class="file-name-line">
        <span v-for="(seg, i) in highlightSegments(message.attachment.file_name)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
      </div>
      <div class="rich-caption" v-if="message.message_text">
        <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
      </div>
    </div>

    <div v-else-if="message.message_type === 'audio' && message.attachment" class="media-wrap">
      <div class="audio-card">
        <div class="audio-label">{{ message.is_voice_note ? 'Voice message' : 'Audio' }}</div>
        <audio class="message-audio" controls preload="none" v-bind:src="message.attachment.preview_url"></audio>
      </div>
      <div class="rich-caption" v-if="message.message_text">
        <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
      </div>
    </div>

    <div v-else-if="message.message_type === 'file' && message.attachment" class="file-wrap">
      <div class="file-card">
        <span class="file-icon">📄</span>
        <span class="file-info">
          <span class="file-card-name">
          <span v-for="(seg, i) in highlightSegments(message.attachment.file_name)" v-bind:key="i">
            <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
            <span v-else v-text="seg.value"></span>
          </span>
        </span>
          <span class="file-card-size">{{ sizeLabel(message.attachment.file_size) }}</span>
        </span>
        <a class="file-download" v-bind:href="message.attachment.download_url" aria-label="Download file" download="download">Download</a>
      </div>
      <div class="rich-caption" v-if="message.message_text">
        <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
        <ChatLinkCard v-if="firstLink(message.message_text) && !this.searchTerm" v-bind:url="firstLink(message.message_text)" />
      </div>
    </div>

    <div v-else-if="message.message_type === 'contact' && message.contact" class="contact-card">
      <span class="contact-mark">👤</span>
      <span class="contact-copy">
        <span class="contact-card-name">
          <span v-for="(seg, i) in highlightSegments(message.contact.display_name)" v-bind:key="i">
            <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
            <span v-else v-text="seg.value"></span>
          </span>
        </span>
        <span class="contact-card-role">{{ roleText(message.contact.role_label) }}</span>
      </span>
    </div>

    <div v-else-if="message.message_type === 'poll' && message.poll" class="poll-card">
      <div class="poll-question">
        <span v-for="(seg, i) in highlightSegments(message.poll.question)" v-bind:key="i">
          <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
          <span v-else v-text="seg.value"></span>
        </span>
      </div>
      <div v-if="message.poll.is_closed" class="poll-hint poll-hint-closed">Poll closed</div>
      <div v-else class="poll-hint">Select one</div>
      <div class="poll-options">
        <button
          type="button"
          class="poll-row"
          v-bind:class="message.poll.my_vote === option.index ? 'poll-row-mine' : ''"
          v-bind:disabled="message.poll.is_closed"
          v-bind:aria-label="'Vote for ' + option.text"
          v-for="option in message.poll.options"
          v-bind:key="option.index"
          v-on:click="vote(option)"
        >
          <span class="poll-radio">
            <span v-if="message.poll.my_vote === option.index" class="poll-radio-check">✓</span>
          </span>
          <span class="poll-row-body">
            <span class="poll-row-top">
              <span class="poll-option-text">
              <span v-for="(seg, i) in highlightSegments(option.text)" v-bind:key="i">
                <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
                <span v-else v-text="seg.value"></span>
              </span>
            </span>
              <span class="poll-count">{{ option.count }}</span>
            </span>
            <span class="poll-bar">
              <span class="poll-bar-fill" v-bind:style="{ width: percent(option.count, message.poll.total_votes) + '%' }"></span>
            </span>
          </span>
        </button>
      </div>
      <div v-if="votesOpen" class="votes-panel">
        <div class="votes-title">Votes</div>
        <div class="votes-row" v-for="option in message.poll.options" v-bind:key="'votes-' + option.index">
          <span class="votes-row-top">
            <span class="votes-option">{{ option.text }}</span>
            <span class="votes-count">{{ option.count }}</span>
          </span>
          <span v-if="message.poll.can_view_voters && option.voters && option.voters.length" class="votes-names">{{ option.voters.join(', ') }}</span>
          <span v-else-if="message.poll.can_view_voters" class="votes-names">No votes yet</span>
          <span v-else class="votes-names">Names hidden</span>
        </div>
      </div>
      <div class="poll-foot">
        <span>{{ message.poll.total_votes }} vote{{ message.poll.total_votes === 1 ? '' : 's' }}</span>
        <span class="poll-foot-actions">
          <button type="button" class="poll-view-btn" v-bind:aria-expanded="votesOpen ? 'true' : 'false'" v-on:click="toggleVotes">
            {{ votesOpen ? 'Hide votes' : 'View votes' }}
          </button>
          <button
            type="button"
            class="poll-close-btn"
            v-if="message.poll.can_close && !message.poll.is_closed"
            v-on:click="$emit('close-poll', message.poll.name)"
          >Close poll</button>
        </span>
      </div>
    </div>

    <div v-else-if="message.message_type === 'meeting' && meetingUnavailable()" class="meeting-card meeting-card-unavailable">
      <span class="meeting-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="16" height="16"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 7v6M12 16.5v.5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>
      </span>
      <span class="meeting-copy">
        <span class="meeting-top"><span class="meeting-title"><span v-for="(seg, i) in highlightSegments('Meeting unavailable')" v-bind:key="i"><mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark><span v-else v-text="seg.value"></span></span></span></span>
        <span class="meeting-sub">This meeting link is no longer available.</span>
      </span>
    </div>

    <div v-else-if="message.message_type === 'meeting'" class="meeting-card">
      <span v-bind:class="meetingIconClass()" class="meeting-icon" aria-hidden="true">
        <svg v-if="meetingTypeLabel() === 'Audio meeting'" viewBox="0 0 24 24" width="16" height="16"><path d="M6.5 4.5l3 4-1.8 2.2c.9 1.9 2.7 3.7 4.6 4.6l2.2-1.8 4 3-1 3.2c-.3.9-1.2 1.4-2.1 1.2C9.7 20 4 14.3 3.3 7.6c-.2-.9.3-1.8 1.2-2.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
        <svg v-else viewBox="0 0 24 24" width="16" height="16"><rect x="3" y="6" width="13" height="12" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M16 10l5-3v10l-5-3z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
      </span>
      <span class="meeting-copy">
        <span class="meeting-top">
          <span class="meeting-title"><span v-for="(seg, i) in highlightSegments(meetingTitle())" v-bind:key="i"><mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark><span v-else v-text="seg.value"></span></span></span>
          <span v-bind:class="meetingStatusClass()" class="meeting-status">{{ meetingStatusLabel() }}</span>
        </span>
        <span class="meeting-sub">{{ meetingTypeLabel() }}<span v-if="meetingWhen()"> · {{ meetingWhen() }}</span></span>
        <span v-if="meetingOrganiser()" class="meeting-organiser">by {{ meetingOrganiser() }}</span>
      </span>
      <span class="meeting-actions">
        <button type="button" class="meeting-open-btn" v-on:click="openMeeting">{{ meetingButtonLabel() }}</button>
        <button
          v-if="canCancelMeeting()"
          type="button"
          class="meeting-cancel-btn"
          aria-label="Cancel meeting"
          v-on:click="cancelMeeting($event)"
        >Cancel</button>
      </span>
    </div>

    <div v-else class="rich-text">
      <span v-for="(seg, i) in highlightSegments(message.message_text)" v-bind:key="i">
        <mark v-if="seg.kind === 'hit'" class="msg-hit" v-bind:class="{ 'msg-hit-active': seg.active, 'msg-hit-current': seg.active }" v-text="seg.value"></mark>
        <span v-else v-text="seg.value"></span>
      </span>
      <ChatLinkCard v-if="firstLink(message.message_text) && !this.searchTerm" v-bind:url="firstLink(message.message_text)" />
    </div>
  </div>
</template>

<script>
import ChatLinkCard from '@/components/messages/ChatLinkCard.vue'

export default {
  name: 'MessageRich',
  components: {
    ChatLinkCard
  },
  props: {
    message: {
      type: Object,
      required: true
    },
    time: {
      type: String,
      default: ''
    },
    searchTerm: {
      type: String,
      default: ''
    },
    searchActiveName: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      votesOpen: false
    }
  },
  methods: {
    linkParts(value) {
      var text = String(value || '')
      var pattern = /https?:\/\/[^\s<]+/g
      var result = []
      var last = 0
      var match = pattern.exec(text)
      while (match !== null) {
        var link = match[0]
        var trailing = ''
        while (link.length > 0 && '.,!?;:)]}'.indexOf(link.charAt(link.length - 1)) >= 0) {
          trailing = link.charAt(link.length - 1) + trailing
          link = link.substring(0, link.length - 1)
        }
        if (match.index > last) {
          result.push({ kind: 'text', value: text.substring(last, match.index), href: '' })
        }
        if (link) {
          result.push({ kind: 'link', value: link, href: link })
        }
        last = match.index + link.length + trailing.length
        match = pattern.exec(text)
      }
      if (last < text.length) {
        result.push({ kind: 'text', value: text.substring(last), href: '' })
      }
      return result
    },
    firstLink(value) {
      var parts = this.linkParts(value)
      var i = 0
      while (i < parts.length) {
        if (parts[i].kind === 'link') {
          return parts[i].href
        }
        i = i + 1
      }
      return ''
    },
    isActiveMatch() {
      return String(this.message.name || '') === String(this.searchActiveName || '')
    },
    highlightSegments(text) {
      var s = String(text || '')
      var t = String(this.searchTerm || '')
      if (!t || !this.searchTerm) {
        return [{ kind: 'text', value: s }]
      }
      var lower = s.toLowerCase()
      var lt = t.toLowerCase()
      var idx = lower.indexOf(lt)
      if (idx < 0) {
        return [{ kind: 'text', value: s }]
      }
      var result = []
      var last = 0
      var active = this.isActiveMatch()
      while (idx >= 0) {
        if (idx > last) {
          result.push({ kind: 'text', value: s.substring(last, idx) })
        }
        result.push({ kind: 'hit', value: s.substring(idx, idx + t.length), active: active })
        last = idx + t.length
        idx = lower.indexOf(lt, last)
      }
      if (last < s.length) {
        result.push({ kind: 'text', value: s.substring(last) })
      }
      return result
    },
    playVideo() {
      var video = this.$refs.videoEl
      if (video && video.play) {
        video.play()
      }
    },
    sizeLabel(size) {
      var value = Number(size || 0)
      if (value < 1024) {
        return String(value) + ' B'
      }
      if (value < 1024 * 1024) {
        return String(Math.round(value / 1024)) + ' KB'
      }
      return String((value / (1024 * 1024)).toFixed(1)) + ' MB'
    },
    percent(count, total) {
      var all = Number(total || 0)
      if (all <= 0) {
        return 0
      }
      return Math.round((Number(count || 0) * 100) / all)
    },
    roleText(label) {
      if (label === 'Admin' || label === 'Instructor' || label === 'Student') {
        return label
      }
      return ''
    },
    vote(option) {
      var poll = this.message.poll
      if (!poll || poll.is_closed || !option) {
        return
      }
      var index = Number(option.index || 0)
      if (poll.my_vote === index) {
        index = 0
      }
      this.$emit('vote', { poll: poll.name, index: index })
    },
    toggleVotes() {
      this.votesOpen = !this.votesOpen
    },
    meetingInfo() {
      return this.message.meeting || {}
    },
    meetingTitle() {
      return String(this.meetingInfo().title || '') || 'Meeting'
    },
    meetingUnavailable() {
      var meeting = this.message.meeting
      if (!meeting) {
        return true
      }
      var status = String(meeting.status || '').toLowerCase()
      return status === 'unavailable' || !meeting.join_url
    },
    meetingStatus() {
      return String(this.meetingInfo().status || '') || 'Scheduled'
    },
    meetingStatusLabel() {
      var meeting = this.meetingInfo()
      var status = this.meetingStatus()
      if (status === 'Ended' && meeting.duration_label) {
        return 'Ended · ' + meeting.duration_label
      }
      if (status === 'Cancelled') {
        return 'Cancelled'
      }
      return status || 'Scheduled'
    },
    meetingStatusClass() {
      var value = this.meetingStatus().toLowerCase()
      if (value === 'live' || value === 'ended' || value === 'cancelled') {
        return 'meeting-status meeting-status-' + value
      }
      return 'meeting-status meeting-status-scheduled'
    },
    meetingTypeLabel() {
      var value = String(this.meetingInfo().meeting_type || '').toLowerCase()
      if (value === 'audio') {
        return 'Audio meeting'
      }
      return 'Video meeting'
    },
    meetingIconClass() {
      if (this.meetingTypeLabel() === 'Audio meeting') {
        return 'meeting-icon meeting-icon-audio'
      }
      return 'meeting-icon meeting-icon-video'
    },
    meetingOrganiser() {
      var meeting = this.meetingInfo()
      return String(meeting.organiser_name || meeting.organiser || '')
    },
    meetingWhen() {
      var meeting = this.meetingInfo()
      var value = String(meeting.scheduled_start || meeting.started_at || '')
      if (!value) {
        return ''
      }
      var date = new Date(value.replace(' ', 'T'))
      if (isNaN(date.getTime())) {
        return value
      }
      var zone = ''
      if (window.Intl && Intl.DateTimeFormat) {
        zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ''
      }
      return date.toLocaleString() + (zone ? ' (' + zone + ')' : '')
    },
    meetingButtonLabel() {
      var meeting = this.meetingInfo()
      var status = this.meetingStatus().toLowerCase()
      if (status === 'ended' || status === 'cancelled') {
        return 'View'
      }
      if (status === 'live' && meeting.join_url) {
        return 'Join'
      }
      return meeting.join_url ? 'Open' : 'View'
    },
    openMeeting() {
      if (this.message.meeting && this.message.meeting.join_url) {
        this.$emit('open-meeting', this.message.meeting)
      }
    },
    canCancelMeeting() {
      var meeting = this.message && this.message.meeting ? this.message.meeting : null
      if (!meeting || meeting.can_cancel !== true) {
        return false
      }
      var status = String(meeting.status || '')
      return status === 'Scheduled' || status === 'Live'
    },
    cancelMeeting(event) {
      if (event) {
        if (event.preventDefault) event.preventDefault()
        if (event.stopPropagation) event.stopPropagation()
      }
      var meeting = this.message && this.message.meeting ? this.message.meeting : null
      if (!meeting || this.canCancelMeeting() !== true) {
        return
      }
      this.$emit('cancel-meeting', meeting)
    },
    viewImage() {
      if (this.message.attachment) {
        this.$emit('view-image', {
          url: this.message.attachment.preview_url,
          name: this.message.attachment.file_name || 'Photo'
        })
      }
    }
  }
}
</script>

<style scoped>
.message-rich {
  min-width: 0;
}
.msg-hit {
  background: var(--messages-hit-bg, #ffe066);
  color: var(--messages-hit-text, #000000);
  padding: 0 2px;
  border-radius: 2px;
}
.msg-hit.msg-hit-active {
  background: var(--messages-hit-active-bg, #ffd54f);
  color: var(--messages-hit-text, #000000);
  box-shadow: 0 0 0 1px var(--messages-hit-text, #000000);
}
.msg-hit.msg-hit-current {
  background: var(--messages-hit-active-bg, var(--qb-border-accent, #f0dce8));
  color: var(--messages-hit-text, var(--qb-text, #000000));
  box-shadow: 0 0 0 1px var(--qb-primary-text, #a43678);
  outline: 1px solid var(--qb-primary-text, #a43678);
}
.rich-text,
.rich-caption {
  font-size: 13px;
  line-height: 1.45;
  white-space: pre-wrap;
  word-break: break-word;
  color: var(--qb-text, #1f2937);
}
html[data-theme="dark"] .rich-text,
html[data-theme="dark"] .rich-caption {
  color: var(--qb-text, #f8f6fc);
}
.rich-text a,
.rich-caption a {
  color: inherit;
  text-decoration: underline;
}
.sticker-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3px 0;
}
.sticker-emoji {
  font-size: 44px;
  line-height: 1.1;
}
.media-wrap {
  min-width: 0;
}
.media-card {
  position: relative;
  width: fit-content;
  max-width: 100%;
  box-sizing: border-box;
  padding: 2px;
  border-radius: 18px;
  background: linear-gradient(135deg, #c8499a, #e07ab8);
  box-shadow: 0 5px 14px rgba(200, 73, 154, 0.18);
  overflow: hidden;
}
.image-button {
  display: block;
  width: 100%;
  padding: 0;
  border: none;
  border-radius: 14px;
  background: var(--qb-surface, #ffffff);
  cursor: pointer;
}
.message-image {
  display: block;
  width: 100%;
  max-width: 280px;
  max-height: 220px;
  object-fit: cover;
  border-radius: 14px;
}
.message-video {
  display: block;
  width: 100%;
  max-width: 280px;
  max-height: 220px;
  border-radius: 14px;
  background: var(--qb-surface-soft, #f8f6ff);
}
.video-play {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  transform: translate(-50%, -50%);
  border: 2px solid rgba(255, 255, 255, 0.92);
  border-radius: 50%;
  background: rgba(200, 73, 154, 0.78);
  color: #ffffff;
  cursor: pointer;
}
.video-play:hover {
  background: rgba(200, 73, 154, 0.86);
}
.media-time {
  position: absolute;
  right: 8px;
  bottom: 8px;
  padding: 2px 6px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.86);
  color: var(--qb-text, #1f2937);
  font-size: 9px;
  font-weight: 700;
}
.audio-card {
  min-width: 200px;
  max-width: 280px;
  box-sizing: border-box;
  padding: 8px 9px;
  border: 1px solid #f0dce8;
  border-left: 3px solid #c8499a;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #fffafd 100%);
  box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
}
.msg-bubble-own .audio-card,
.msg-bubble-other .audio-card {
  border-color: #f0dce8;
  border-left-color: #c8499a;
  background: #fffafd;
  color: var(--qb-text, #1f2937);
}
.message-audio {
  display: block;
  width: 100%;
  max-width: 260px;
}
.file-name-line,
.audio-label {
  margin-top: 4px;
  font-size: 10px;
  opacity: 0.85;
  word-break: break-word;
}
.file-card,
.contact-card {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
  padding: 8px 9px;
  border: 1px solid #f0dce8;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #fffafd 100%);
  box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
  color: var(--qb-text, #1f2937);
}
.msg-bubble-own .file-card,
.msg-bubble-own .contact-card,
.msg-bubble-other .file-card,
.msg-bubble-other .contact-card {
  border-color: #f0dce8;
  background: #fffafd;
  color: var(--qb-text, #1f2937);
}
.file-icon,
.contact-mark {
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: var(--qb-surface-soft, #f8f6ff);
  font-size: 18px;
}
.msg-bubble-own .file-icon,
.msg-bubble-own .contact-mark,
.msg-bubble-other .file-icon,
.msg-bubble-other .contact-mark {
  background: #fdf2f8;
}
.file-info,
.contact-copy {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.file-card-name,
.contact-card-name {
  font-size: 11px;
  font-weight: 800;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.file-card-size,
.contact-card-role {
  font-size: 10px;
  opacity: 0.85;
}
.file-download {
  flex: 0 0 auto;
  padding: 5px 8px;
  border: 1px solid #e7c6dc;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 800;
  text-decoration: none;
  color: #a43678;
  background: #fff7fb;
}
.file-download:hover { background: #fdeef7; }
.msg-bubble-own .file-download,
.msg-bubble-other .file-download {
  border-color: #e7c6dc;
  color: #a43678;
  background: #fff7fb;
}
.meeting-card {
  display: flex;
  align-items: center;
  gap: 9px;
  width: 100%;
  min-width: 220px;
  box-sizing: border-box;
  padding: 9px 10px;
  border: 1px solid #f7edf3;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #fdfbff 100%);
  box-shadow: 0 3px 10px rgba(200, 73, 154, 0.07);
  color: var(--qb-text, #1f2937);
}
.meeting-card-unavailable {
  min-width: 0;
  padding: 7px 9px;
  border-color: #f0d9e8;
  background: linear-gradient(180deg, #fffafc 0%, #fff5fb 100%);
}
.msg-bubble-own .meeting-card,
.msg-bubble-other .meeting-card {
  border-color: rgba(255, 255, 255, 0.28);
  background: rgba(255, 255, 255, 0.14);
  color: #ffffff;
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
.msg-bubble-own .meeting-icon,
.msg-bubble-other .meeting-icon {
  background: #f8fafc;
  color: #453D89;
  border: 1px solid #e2e8f0;
}
.meeting-copy {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
  color: var(--qb-text, #1f2937);
}
.meeting-top {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  min-width: 0;
}
.meeting-title {
  flex: 1 1 auto;
  min-width: 0;
  font-size: 12px;
  font-weight: 800;
  line-height: 1.35;
  word-break: break-word;
  color: var(--qb-text-strong, #1e293b);
}
.meeting-status {
  flex: 0 0 auto;
  padding: 2px 7px;
  border-radius: 999px;
  background: #fdf2f8;
  color: #be3f8a;
  border: 1px solid #f7d7ea;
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
.msg-bubble-own .meeting-status,
.msg-bubble-other .meeting-status {
  background: #fdf2f8;
  color: #be3f8a;
  border: 1px solid #f7d7ea;
}
.meeting-sub,
.meeting-organiser {
  font-size: 10px;
  color: var(--qb-muted, #64748b);
}
.meeting-actions {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex: 0 0 auto;
  align-self: flex-start;
  flex-wrap: wrap;
}
.meeting-open-btn,
.meeting-cancel-btn {
  flex: 0 0 auto;
  min-height: 30px;
  box-sizing: border-box;
  padding: 5px 10px;
  border-radius: 999px;
  font-family: inherit;
  font-size: 10px;
  font-weight: 800;
  cursor: pointer;
}
.meeting-open-btn {
  border: 1px solid #e7c6dc;
  background: #fff7fb;
  color: #a43678;
}
.meeting-open-btn:hover { background: #fdeef7; }
.meeting-cancel-btn {
  border: 1px solid #e3d2dd;
  background: #fff;
  color: #7a5b6d;
}
.meeting-cancel-btn:hover { background: #faf6f8; }
.msg-bubble-own .meeting-open-btn,
.msg-bubble-other .meeting-open-btn {
  border-color: #e7c6dc;
  background: #fff7fb;
  color: #a43678;
}
.msg-bubble-own .meeting-cancel-btn,
.msg-bubble-other .meeting-cancel-btn {
  border-color: #e3d2dd;
  background: #fff;
  color: #7a5b6d;
}
.meeting-open-btn:focus-visible {
  outline: 2px solid #c8499a;
  outline-offset: 2px;
}
.poll-card {
  width: 100%;
  min-width: 220px;
  box-sizing: border-box;
  padding: 10px;
  border: 1px solid #ead7e5;
  border-radius: 16px;
  background: #fffafd;
}
.poll-question {
  margin-bottom: 3px;
  font-size: 15px;
  font-weight: 800;
  line-height: 1.35;
  word-break: break-word;
}
.poll-hint {
  margin-bottom: 9px;
  font-size: 10px;
  opacity: 0.82;
}
.poll-hint-closed {
  font-weight: 800;
}
.poll-options {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.poll-row {
  width: 100%;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 9px 8px;
  border: 1px solid #ead7e5;
  border-radius: 10px;
  background: #ffffff;
  color: var(--qb-text, #1f2937);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}
.poll-row-mine {
  border-color: #d88ab8;
  background: #fff7fb;
}
.poll-row:disabled {
  cursor: default;
  opacity: 1;
}
.poll-radio {
  width: 18px;
  height: 18px;
  flex: 0 0 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  border: 2px solid #d8b8cd;
  border-radius: 50%;
  color: #ffffff;
  font-size: 11px;
  line-height: 1;
  background: #fff;
}
.poll-row-mine .poll-radio {
  border-color: transparent;
  background: linear-gradient(135deg, #453D89, #C8499A);
}
.poll-radio-check {
  font-weight: 900;
}
.poll-row-body {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.poll-row-top {
  display: flex;
  align-items: baseline;
  gap: 8px;
}
.poll-option-text {
  flex: 1 1 auto;
  min-width: 0;
  font-size: 12px;
  font-weight: 700;
  line-height: 1.35;
  word-break: break-word;
  color: var(--qb-text, #1f2937);
}
.poll-count {
  flex: 0 0 auto;
  min-width: 14px;
  font-size: 11px;
  font-weight: 800;
  text-align: right;
  color: var(--qb-muted, #64748b);
}
.poll-bar {
  display: block;
  width: 100%;
  height: 4px;
  border-radius: 999px;
  background: rgba(200, 73, 154, 0.12);
  overflow: hidden;
}
.poll-bar-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(135deg, #453D89, #C8499A);
}
.votes-panel {
  margin-top: 9px;
  padding: 8px;
  border: 1px solid #ead7e5;
  border-radius: 9px;
  background: #ffffff;
}
.votes-title {
  margin-bottom: 6px;
  font-size: 10px;
  font-weight: 800;
  color: var(--qb-muted, #64748b);
}
.votes-row {
  padding: 5px 0;
  border-top: 1px solid #f0e3ec;
  font-size: 10px;
  color: var(--qb-text, #334155);
}
.votes-row-top {
  display: flex;
  align-items: baseline;
  gap: 8px;
}
.votes-option {
  flex: 1 1 auto;
  min-width: 0;
  font-weight: 700;
  word-break: break-word;
}
.votes-count {
  flex: 0 0 auto;
  font-weight: 800;
}
.votes-names {
  display: block;
  margin-top: 2px;
  opacity: 0.82;
  word-break: break-word;
}
.poll-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 9px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
  font-size: 10px;
}
.poll-foot-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.poll-view-btn,
.poll-close-btn {
  border: none;
  padding: 0;
  background: transparent;
  color: inherit;
  font-family: inherit;
  font-size: 10px;
  font-weight: 800;
  text-decoration: underline;
  cursor: pointer;
}
@media (max-width: 480px) {
  .meeting-card {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: center;
    gap: 4px 9px;
    min-width: 0;
  }
  .meeting-icon {
    grid-column: 1;
    grid-row: 1;
    align-self: start;
  }
  .meeting-copy {
    display: contents;
  }
  .meeting-top {
    grid-column: 2;
    grid-row: 1;
    flex-wrap: wrap;
  }
  .meeting-sub,
  .meeting-organiser {
    grid-column: 1 / -1;
  }
  .meeting-actions {
    grid-column: 1 / -1;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }
  .meeting-open-btn,
  .meeting-cancel-btn {
    width: 100%;
    min-height: 40px;
    margin-left: 0;
    justify-content: center;
  }
}
@media (max-width: 360px) {
  .meeting-card,
  .poll-card {
    min-width: 0;
  }
  .poll-row {
    padding: 8px 6px;
  }
}

html[data-theme="dark"] .file-card,
html[data-theme="dark"] .contact-card,
html[data-theme="dark"] .audio-card,
html[data-theme="dark"] .poll-card,
html[data-theme="dark"] .votes-panel,
html[data-theme="dark"] .msg-bubble-own .file-card,
html[data-theme="dark"] .msg-bubble-own .contact-card,
html[data-theme="dark"] .msg-bubble-other .file-card,
html[data-theme="dark"] .msg-bubble-other .contact-card,
html[data-theme="dark"] .msg-bubble-own .audio-card,
html[data-theme="dark"] .msg-bubble-other .audio-card {
  background: var(--qb-surface-soft, #1b1826) !important;
  border-color: var(--qb-border, #2d2938) !important;
  color: var(--qb-text, #f8f6fc) !important;
}
html[data-theme="dark"] .file-download,
html[data-theme="dark"] .meeting-open-btn,
html[data-theme="dark"] .msg-bubble-own .file-download,
html[data-theme="dark"] .msg-bubble-other .file-download,
html[data-theme="dark"] .msg-bubble-own .meeting-open-btn,
html[data-theme="dark"] .msg-bubble-other .meeting-open-btn {
  background: #2a2230 !important;
  color: #f2c6df !important;
  border-color: #5a3a52 !important;
}
html[data-theme="dark"] .meeting-cancel-btn,
html[data-theme="dark"] .msg-bubble-own .meeting-cancel-btn,
html[data-theme="dark"] .msg-bubble-other .meeting-cancel-btn {
  background: #1d1821 !important;
  color: #d7c5d1 !important;
  border-color: rgba(200, 73, 154, 0.2) !important;
}
html[data-theme="dark"] .meeting-status,
html[data-theme="dark"] .msg-bubble-own .meeting-status,
html[data-theme="dark"] .msg-bubble-other .meeting-status {
  background: rgba(200,73,154,0.16) !important;
  color: #f2c6df !important;
  border-color: rgba(200,73,154,0.28) !important;
}
html[data-theme="dark"] .meeting-icon,
html[data-theme="dark"] .msg-bubble-own .meeting-icon,
html[data-theme="dark"] .msg-bubble-other .meeting-icon {
  background: #2a2230 !important;
  color: #f2c6df !important;
  border-color: #5a3a52 !important;
}
html[data-theme="dark"] .poll-row {
  background: var(--qb-surface, #17151f) !important;
  border-color: var(--qb-border, #2d2938) !important;
  color: var(--qb-text, #f8f6fc) !important;
}
html[data-theme="dark"] .poll-row-mine { background: #2a2230 !important; border-color: #7a4a6a !important; }
html[data-theme="dark"] .poll-option-text,
html[data-theme="dark"] .votes-row,
html[data-theme="dark"] .meeting-title,
html[data-theme="dark"] .meeting-sub,
html[data-theme="dark"] .meeting-organiser { color: var(--qb-text, #f8f6fc) !important; }
html[data-theme="dark"] .poll-count,
html[data-theme="dark"] .votes-title,
html[data-theme="dark"] .poll-hint { color: var(--qb-muted, #c6c0d0) !important; }

</style>
