<template>
  <div class="doubt-page">
    <main class="main-content">
      <div class="ask-shell">
        <section class="page-header page-top-safe">
        <PortalMenuButton />
        <div class="header-left">
          <div class="title-row">
            <div class="title-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
                <path d="M8 7h7M8 10h5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
              </svg>
            </div>
            <h1>Ask a Doubt</h1>
          </div>
          <p class="page-subtitle">Get clear, class-based answers from your notes.</p>
        </div>
        <div class="header-actions">
          <div class="header-badges">
            <span class="header-badge">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v15H5.5A1.5 1.5 0 0 0 4 20.5v-15Z" stroke="currentColor" stroke-width="1.6"/><path d="M20 5.5A1.5 1.5 0 0 0 18.5 4H13v15h5.5a1.5 1.5 0 0 1 1.5 1.5v-15Z" stroke="currentColor" stroke-width="1.6"/></svg>
              <span>Notes-backed</span>
            </span>
            <span class="header-badge quiet">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M12 3 5 6v5c0 4.4 2.9 8.3 7 9.5 4.1-1.2 7-5.1 7-9.5V6l-7-3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="m9 12 2 2 4-4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
              <span>Student only</span>
            </span>
          </div>
          <img :src="doubtGif" alt="" class="header-bot" aria-hidden="true" />
        </div>
      </section>

      <div v-if="error" class="error-box">
        <div class="error-icon">!</div>
        <div class="error-content">
          <strong>Could not load doubt solver</strong>
          <p>{{ error }}</p>
        </div>
        <button class="retry-btn" @click="loadContext">Retry</button>
      </div>

      <div class="layout">
        <section class="chat-card">
          <div class="chat-head">
            <div class="chat-head-left">
              <img :src="doubtGif" alt="" class="chat-mascot" aria-hidden="true" />
              <div class="tutor-avatar" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none">
                  <path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8L12 3Z" fill="currentColor"/>
                  <path d="M18.2 14l.8 1.8 1.8.8-1.8.8-.8 1.8-.8-1.8-1.8-.8 1.8-.8.8-1.8Z" fill="currentColor" opacity=".75"/>
                </svg>
              </div>
              <div>
                <h2>Study Buddy</h2>
                <p class="muted"><span class="status-dot"></span>Online</p>
              </div>
            </div>
            <div class="chat-tools">
              <button class="ghost-btn history-toggle" type="button" @click="historyOpen = !historyOpen" title="Recent doubts">
                <svg viewBox="0 0 24 24" width="15" height="15" fill="none" aria-hidden="true"><path d="M12 7v5l3 2m4-2a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
                <span>History</span>
              </button>
              <button class="ghost-btn" type="button" @click="newChat" title="Start a fresh chat">
                <svg viewBox="0 0 24 24" width="15" height="15" fill="none" aria-hidden="true"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
                <span>New chat</span>
              </button>
              <button class="ghost-btn danger" type="button" @click="clearChat" :disabled="messages.length === 0" title="Clear current chat">
                <svg viewBox="0 0 24 24" width="15" height="15" fill="none" aria-hidden="true"><path d="M4 7h16M9 7V4h6v3m-8 0 1 13h8l1-13M10 11v5m4-5v5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
                <span>Clear chat</span>
              </button>
            </div>
          </div>

          <div class="messages study-buddy-scroll" ref="messagesRef">
            <div v-if="loadingHistory" class="state-text">Loading previous doubts...</div>

            <div v-if="!loadingHistory && messages.length === 0" class="empty-state">
              <div class="empty-hero">
                <div class="empty-illust" aria-hidden="true">
                  <img :src="doubtGif" alt="" class="empty-bot" />
                </div>
                <div class="empty-copy">
                  <p class="eyebrow">Your study assistant</p>
                  <h3>What would you like to understand?</h3>
                  <p>Ask a question from your notes and get a clear, step-by-step explanation in your class context.</p>
                </div>
              </div>
              <div class="suggestions-label">Try asking</div>
              <div class="suggestions">
                <button type="button" class="suggestion" @click="useSuggestion('Explain this topic in simple words')">
                  <span class="sug-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="M4 6.5A2.5 2.5 0 0 1 6.5 4H20v14H6.5A2.5 2.5 0 0 1 4 15.5v-9Z" stroke="currentColor" stroke-width="1.6"/><path d="M8 8h7M8 11h5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
                  </span>
                  <span>Explain a topic</span>
                </button>
                <button type="button" class="suggestion" @click="useSuggestion('Give me a simple example for this topic')">
                  <span class="sug-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2Z" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
                  </span>
                  <span>Show an example</span>
                </button>
                <button type="button" class="suggestion" @click="useSuggestion('Please explain this step by step')">
                  <span class="sug-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
                  </span>
                  <span>Break it down</span>
                </button>
                <button type="button" class="suggestion" @click="useSuggestion('Give me 3 practice questions with answers')">
                  <span class="sug-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7l-5-5Z" stroke="currentColor" stroke-width="1.6"/><path d="M14 2v5h5M9 13h6M9 17h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
                  </span>
                  <span>Practice questions</span>
                </button>
              </div>
            </div>

            <div v-for="(m, idx) in messages" :key="m.id || idx" class="msg" :class="'msg-' + m.role">
              <div v-if="m.role === 'assistant'" class="msg-avatar" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="14" height="14" fill="none"><path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8L12 3Z" fill="currentColor"/></svg>
              </div>
              <div class="msg-bubble">
                <div class="msg-meta">
                  <span class="msg-role">{{ m.role === 'user' ? 'You' : 'Study Buddy' }}</span>
                </div>
                <div v-if="m.attachment" class="msg-attachment">
                  <a :href="m.attachment" target="_blank" rel="noopener noreferrer" class="attach-link">
                    <svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><path d="m21 8-9.2 9.2a3 3 0 1 1-4.2-4.2L16 4.6a2 2 0 1 1 2.8 2.8L10.4 16" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
                    <span>Attached image/file</span>
                  </a>
                </div>
                <div class="msg-text" v-html="formatAnswer(m.text)"></div>

                <div v-if="m.sources && m.sources.length" class="sources">
                  <div class="sources-title">
                    <svg viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M4 6.5A2.5 2.5 0 0 1 6.5 4H20v14H6.5A2.5 2.5 0 0 1 4 15.5v-9Z" stroke="currentColor" stroke-width="1.6"/></svg>
                    <span>From your class notes</span>
                  </div>
                  <div class="source-pills">
                    <span class="source-pill" v-for="(s, i) in m.sources" :key="i">{{ s.title || s.subject || s.topic || 'Class note' }}</span>
                  </div>
                </div>

                <div v-if="m.links && m.links.length" class="links">
                  <div class="sources-title">
                    <svg viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M10 14 21 3m-6-1h7v7M21 14v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
                    <span>Learn more</span>
                  </div>
                  <div class="link-list">
                    <a v-for="(l, i) in m.links" :key="i" :href="l.url" target="_blank" rel="noopener noreferrer" class="learn-link">
                      <span class="learn-icon" :class="l.kind === 'youtube' || l.kind === 'youtube_search' ? 'yt' : 'ref'">
                        <svg v-if="l.kind === 'youtube' || l.kind === 'youtube_search'" viewBox="0 0 24 24" width="12" height="12" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
                        <svg v-else viewBox="0 0 24 24" width="12" height="12" fill="none" aria-hidden="true"><path d="M14 5h5v5M10 14 19 5M19 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
                      </span>
                      <span class="learn-label">{{ l.label || 'Open link' }}</span>
                    </a>
                  </div>
                </div>

                <div v-if="m.role === 'assistant' && m.text && !m.pending" class="answer-actions">
                  <button type="button" class="mini-btn" @click="quickAsk('Please explain this in a simpler way.', 'simpler')">Simpler</button>
                  <button type="button" class="mini-btn" @click="quickAsk('Please give an easy example.', 'example')">Example</button>
                  <button type="button" class="mini-btn" @click="quickAsk('Please explain step by step.', 'steps')">Steps</button>
                  <button type="button" class="mini-btn" @click="quickAsk('Give me 3 practice questions with answers.', 'example')">Practice</button>
                </div>
              </div>
            </div>

            <div v-if="asking" class="msg msg-assistant">
              <div class="msg-avatar" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="14" height="14" fill="none"><path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8L12 3Z" fill="currentColor"/></svg>
              </div>
              <div class="msg-bubble pending">
                <div class="msg-meta"><span class="msg-role">Study Buddy</span></div>
                <div class="typing"><span></span><span></span><span></span></div>
              </div>
            </div>
          </div>

          <div v-if="historyOpen" class="history-drawer">
            <div class="drawer-head">
              <div class="drawer-title">Recent doubts</div>
              <div class="drawer-actions">
                <button v-if="historyItems.length" type="button" class="clear-history-btn" @click="clearAllHistory" :disabled="clearingHistory">
                  {{ clearingHistory ? 'Clearing...' : 'Clear history' }}
                </button>
                <button type="button" class="drawer-close" @click="historyOpen = false" aria-label="Close history">×</button>
              </div>
            </div>
            <div class="drawer-body">
              <div v-if="loadingHistory" class="state-text small">Loading...</div>
              <div v-else-if="!historyItems.length" class="state-text small">No doubts yet.</div>
              <button type="button" class="history-item" v-for="(h, i) in historyItems" :key="h.id || i" @click="openHistory(h); historyOpen = false">
                <span class="history-q">{{ h.question }}</span>
                <span class="history-time">{{ h.time }}</span>
              </button>
            </div>
          </div>

          <div class="composer">
            <div v-if="pendingAttachment" class="attach-preview">
              <div class="attach-preview-left">
                <svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><path d="m21 8-9.2 9.2a3 3 0 1 1-4.2-4.2L16 4.6a2 2 0 1 1 2.8 2.8L10.4 16" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
                <span class="attach-name">{{ pendingAttachment.name || 'Attached file' }}</span>
              </div>
              <button type="button" class="attach-remove" @click="removeAttachment" aria-label="Remove attachment">Remove</button>
            </div>
            <div class="composer-box">
              <input ref="fileInput" type="file" accept="image/*,.pdf,.txt" class="file-input" @change="onFileSelected" />
              <button class="icon-btn" type="button" @click="pickFile" :disabled="asking || loadingContext || uploading" title="Attach image or file">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" aria-hidden="true">
                  <path d="m21 8-9.2 9.2a3 3 0 1 1-4.2-4.2L16 4.6a2 2 0 1 1 2.8 2.8L10.4 16" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
                </svg>
              </button>
              <textarea
                ref="questionInput"
                v-model="question"
                class="question-input"
                rows="1"
                placeholder="Ask your doubt..."
                :disabled="asking || loadingContext"
                @keydown.enter.exact.prevent="submitQuestion()"
              ></textarea>
              <button class="send-btn" type="button" :disabled="asking || uploading || (!question.trim() && !pendingAttachment) || loadingContext" @click="submitQuestion()" aria-label="Send">
                <svg v-if="!asking && !uploading" viewBox="0 0 24 24" width="18" height="18" fill="none" aria-hidden="true">
                  <path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7Z" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span v-else class="send-wait">...</span>
              </button>
            </div>
            <div class="composer-actions">
              <span class="hint">Press Enter to send <span class="dot-sep">·</span> Shift + Enter for a new line <span class="dot-sep">·</span> Attachments supported</span>
            </div>
          </div>
        </section>

        <aside class="side-panel">
          <div class="bot-card">
            <img :src="doubtGif" alt="Ask a doubt assistant" class="bot-gif" />
          </div>

          <div class="info-card history-card">
            <div class="history-card-head">
              <div class="card-kicker">
                <svg viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M12 7v5l3 2m4-2a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
                <span>Recent doubts</span>
              </div>
              <button v-if="historyItems.length" type="button" class="clear-history-btn" @click="clearAllHistory" :disabled="clearingHistory">
                {{ clearingHistory ? 'Clearing...' : 'Clear history' }}
              </button>
            </div>
            <div v-if="loadingHistory" class="state-text small">Loading...</div>
            <div v-else-if="!historyItems.length" class="state-text small">No doubts yet.</div>
            <div v-else class="history-list">
              <button type="button" class="history-item" v-for="(h, i) in historyItems" :key="h.id || i" @click="openHistory(h)" :title="h.question">
                <span class="history-q">{{ h.question }}</span>
                <span class="history-time">{{ h.time }}</span>
              </button>
            </div>
          </div>
        </aside>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { apiGet, apiPost } from '@/lib/api'
import PortalMenuButton from '@/components/PortalMenuButton.vue'
import doubtGif from '@/assets/doubt.gif'

const scope = ref({ standard: '', division: '', program: '', student_name: '', enabled: true })
const messages = ref([])
const question = ref('')
const asking = ref(false)
const loadingContext = ref(true)
const loadingHistory = ref(true)
const clearingHistory = ref(false)
const error = ref('')
const messagesRef = ref(null)
const questionInput = ref(null)
const historyItems = ref([])
const historyOpen = ref(false)
const fileInput = ref(null)
const pendingAttachment = ref(null)
const uploading = ref(false)

function escapeHtml(v) {
  return String(v || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function formatAnswer(text) {
  const safe = escapeHtml(text || '').replace(/\r\n/g, '\n')
  const lines = safe.split('\n')
  let html = ''
  let inList = false
  const closeList = () => { if (inList) { html += '</ul>'; inList = false } }

  for (let raw of lines) {
    const line = raw.trim()
    if (!line) { closeList(); continue }
    const heading = line.match(/^\*\*(.+?)\*\*:?\s*$/)
    if (heading) {
      closeList()
      html += `<div class="ans-heading">${heading[1]}</div>`
      continue
    }
    const bullet = line.match(/^[-*•]\s+(.*)/)
    const num = line.match(/^\d+[\).]\s+(.*)/)
    if (bullet || num) {
      if (!inList) { html += '<ul class="ans-list">'; inList = true }
      const item = (bullet ? bullet[1] : num[1]).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      html += `<li>${item}</li>`
      continue
    }
    closeList()
    html += `<p>${line.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')}</p>`
  }
  closeList()
  return html || escapeHtml(text || '')
}

function getPreferredLanguage() {
  try {
    const match = document.cookie.match(/(?:^|; )googtrans=([^;]+)/)
    if (match) {
      const val = decodeURIComponent(match[1])
      const parts = val.split('/').filter(Boolean)
      if (parts.length >= 2) return parts[parts.length - 1]
    }
  } catch (e) {}
  try {
    const ls = localStorage.getItem('googtrans') || localStorage.getItem('language') || localStorage.getItem('preferred_language')
    if (ls) {
      const parts = String(ls).split('/').filter(Boolean)
      return parts[parts.length - 1] || ls
    }
  } catch (e) {}
  return (navigator.language || 'en').split('-')[0] || 'en'
}

async function loadContext() {
  loadingContext.value = true
  error.value = ''
  try {
    const res = await apiGet('/api/method/frontend_custom_app.api.doubts.get_doubt_context')
    scope.value = res || scope.value
  } catch (e) {
    error.value = e?.message || 'Unable to load your class details.'
  } finally {
    loadingContext.value = false
  }
}

async function loadHistory() {
  loadingHistory.value = true
  try {
    const res = await apiGet('/api/method/frontend_custom_app.api.doubts.get_history', { limit: 20 })
    const rows = Array.isArray(res) ? res : []
    const out = []
    const history = []
    rows.forEach((r) => {
      out.push({ id: r.name + '-q', role: 'user', text: r.question, attachment: r.attachment || '' })
      out.push({ id: r.name + '-a', role: 'assistant', text: r.answer, sources: r.sources || [], links: r.links || [] })
      history.push({ id: r.name, question: r.question, answer: r.answer, time: formatTime(r.creation) })
    })
    messages.value = out
    historyItems.value = history.reverse()
    await scrollToBottom()
  } catch (e) {
    console.warn('Doubt history load failed', e)
  } finally {
    loadingHistory.value = false
  }
}

function formatTime(v) {
  if (!v) return ''
  const d = new Date(String(v).replace(/-/g, '/'))
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleString([], { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })
}

function useSuggestion(text) {
  question.value = text
  nextTick(() => {
    const el = questionInput.value
    if (!el) return
    el.focus()
    try {
      el.setSelectionRange(el.value.length, el.value.length)
    } catch (e) {}
  })
}

function openHistory(h) {
  messages.value = []
  const uid = h.id + '-q'
  messages.value.push({ id: uid, role: 'user', text: h.question })
  messages.value.push({ id: h.id + '-a', role: 'assistant', text: h.answer })
  scrollToBottom()
}

async function clearAllHistory() {
  if (!historyItems.value.length) return
  if (!window.confirm('Clear all saved doubts for this student? This cannot be undone.')) return
  clearingHistory.value = true
  error.value = ''
  try {
    await apiPost('/api/method/frontend_custom_app.api.doubts.clear_history', {})
    messages.value = []
    historyItems.value = []
    question.value = ''
    removeAttachment()
    historyOpen.value = false
  } catch (e) {
    error.value = e?.message || 'Could not clear history. Please try again.'
  } finally {
    clearingHistory.value = false
  }
}

function newChat() {
  messages.value = []
  question.value = ''
  removeAttachment()
  error.value = ''
  nextTick(() => questionInput.value?.focus())
}

function clearChat() {
  messages.value = []
  question.value = ''
  removeAttachment()
  error.value = ''
  nextTick(() => questionInput.value?.focus())
}

function pickFile() {
  if (fileInput.value) fileInput.value.click()
}

function onFileSelected(e) {
  const file = e?.target?.files?.[0]
  if (!file) return
  pendingAttachment.value = { file, name: file.name }
}

function removeAttachment() {
  pendingAttachment.value = null
  if (fileInput.value) fileInput.value.value = ''
}

async function uploadAttachment(file) {
  const form = new FormData()
  form.append('file', file, file.name)
  form.append('is_private', '0')
  const res = await fetch('/api/method/upload_file', {
    method: 'POST',
    body: form,
    credentials: 'include',
    headers: { 'X-Frappe-CSRF-Token': window.csrf_token || (window.frappe && window.frappe.csrf_token) || '' }
  })
  const data = await res.json()
  const msg = data?.message || {}
  if (!res.ok || !msg.file_url) {
    throw new Error((data && (data._server_messages || data.exc_type)) ? 'Upload failed' : 'Upload failed')
  }
  return msg.file_url
}

async function scrollToBottom() {
  await nextTick()
  const el = messagesRef.value
  if (el) el.scrollTop = el.scrollHeight
}

async function submitQuestion(mode) {
  const q = String(question.value || '').trim()
  if ((!q && !pendingAttachment.value) || asking.value || uploading.value) return
  error.value = ''
  let attachmentUrl = ''
  try {
    if (pendingAttachment.value?.file) {
      uploading.value = true
      attachmentUrl = await uploadAttachment(pendingAttachment.value.file)
    }
  } catch (e) {
    uploading.value = false
    error.value = e?.message || 'Could not upload the file.'
    return
  }
  uploading.value = false

  const userText = q || 'Please help with this attached question.'
  messages.value.push({ id: Date.now() + '-q', role: 'user', text: userText, attachment: attachmentUrl })
  question.value = ''
  const wasAttachment = !!pendingAttachment.value
  removeAttachment()
  asking.value = true
  await scrollToBottom()
  try {
    const res = await apiPost('/api/method/frontend_custom_app.api.doubts.ask_doubt', {
      question: userText,
      language: getPreferredLanguage(),
      mode: mode || '',
      attachment: attachmentUrl || ''
    })
    messages.value.push({
      id: (res && res.name) || (Date.now() + '-a'),
      role: 'assistant',
      text: (res && res.answer) || 'No answer received.',
      sources: (res && res.sources) || [],
      links: (res && res.links) || [],
    })
    if (res && res.name) {
      historyItems.value.push({ id: res.name, question: userText, answer: (res && res.answer) || '', time: formatTime(new Date().toISOString()) })
    }
  } catch (e) {
    messages.value.push({
      id: Date.now() + '-e',
      role: 'assistant',
      text: e?.message || 'Something went wrong. Please try again.',
      sources: [],
      links: [],
    })
  } finally {
    asking.value = false
    await scrollToBottom()
  }
}

function quickAsk(text, mode) {
  question.value = text
  submitQuestion(mode)
}

onMounted(async () => {
  await loadContext()
  await loadHistory()
})
</script>

<style scoped>
.doubt-page {
  height: 100%;
  min-height: 0;
  box-sizing: border-box;
  padding: 20px 28px 24px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  color: var(--qb-text);
  background: var(--qb-canvas);
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.main-content { width:100%; height:100%; min-height:0; margin-left:0; padding:0; display:flex; flex-direction:column; overflow:hidden; }

/* The title, chat, and side panel live inside one fully curved surface. */
.ask-shell {
  --outer-radius: 30px;
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  overflow: clip;
  isolation: isolate;
  clip-path: inset(0 round var(--outer-radius));
  -webkit-clip-path: inset(0 round var(--outer-radius));
  background: var(--qb-surface);
  border: 1px solid var(--qb-border);
  border-radius: var(--outer-radius);
  box-shadow: var(--qb-shadow);
  transform: translateZ(0);
}

.page-header {
  display:flex;
  justify-content:flex-start;
  align-items:flex-start;
  gap:12px 16px;
  margin:0;
  padding:18px 22px 16px;
  flex-wrap:wrap;
  flex-shrink:0;
  background:transparent;
  border-bottom:1px solid var(--qb-border-light);
  border-radius:0;
}
.page-header > :deep(.portal-menu-button) { order:-1; flex:0 0 auto; }
.header-left { flex: 1 1 180px; min-width: 0; }
@media (max-width: 1023px) {
  .page-header {
    display: grid !important;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: start;
    gap: 10px 12px;
  }
  .page-header > :deep(.portal-menu-button) { grid-column: 1; grid-row: 1; margin-top: 2px; }
  .page-header > .header-left { grid-column: 2; grid-row: 1; min-width: 0; }
  .page-header .header-actions { grid-column: 1 / -1; width: 100%; margin-left: 0; justify-content:flex-start; }
}
.title-row { display:flex; gap:12px; align-items:center; }
.title-icon { width:40px; height:40px; border-radius:13px; background:var(--qb-surface-soft); color:var(--qb-primary); display:flex; align-items:center; justify-content:center; border:1px solid var(--qb-border); flex-shrink:0; }
h1 { margin:0; font-size:23px; line-height:1.2; color:var(--qb-text-strong); font-weight:700; letter-spacing:-0.01em; }
.page-header p { margin:4px 0 0; color:var(--qb-muted); font-size:12px; }
.header-actions { display:flex; align-items:center; gap:10px; flex-wrap:nowrap; margin-left:auto; }
.header-badges { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.header-badge { height:30px; display:inline-flex; align-items:center; gap:7px; padding:5px 11px; border:1px solid var(--qb-border); background:var(--qb-surface-soft); color:var(--qb-primary-text); border-radius:999px; font-size:11px; font-weight:600; white-space:nowrap; }
.header-badge.quiet { background:transparent; color:var(--qb-muted); }
.header-bot { display:none; width:44px; height:50px; object-fit:contain; flex-shrink:0; }

.error-box { display:flex; gap:12px; align-items:flex-start; background:var(--qb-danger-soft); border:1px solid var(--qb-danger-border); color:var(--qb-danger); padding:10px 12px; border-radius:14px; margin:12px 16px 0; flex-shrink:0; }
.error-icon { width:20px; height:20px; border-radius:50%; background:var(--qb-danger); color:var(--qb-on-brand); display:flex; align-items:center; justify-content:center; font-weight:700; flex-shrink:0; font-size:12px; }
.error-content strong { font-size:13px; }
.error-content p { margin:2px 0 0; font-size:12px; }
.retry-btn { margin-left:auto; border:1px solid var(--qb-danger-border); background:var(--qb-surface); color:var(--qb-danger); padding:6px 10px; border-radius:10px; cursor:pointer; font-size:12px; }

.layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 280px;
  align-items: stretch;
  flex: 1;
  min-height: 0;
  overflow: hidden;
  background: transparent;
  border: 0;
  border-radius: 0;
  box-shadow: none;
}
.chat-card { position:relative; min-width:0; display:flex; flex-direction:column; min-height:0; overflow:hidden; background:transparent; border:0; border-radius:0; }
.chat-head { padding:16px 20px; border-bottom:1px solid var(--qb-border-light); display:flex; justify-content:space-between; gap:16px; align-items:center; background:transparent; flex-shrink:0; border-radius:0; }
.chat-head-left { display:flex; align-items:center; gap:11px; }
.tutor-avatar { width:38px; height:38px; border-radius:12px; background:var(--qb-surface-soft); color:var(--qb-primary); display:flex; align-items:center; justify-content:center; flex-shrink:0; border:1px solid var(--qb-border); }
.chat-mascot { display:none; }
.chat-head h2 { margin:0; font-size:15px; color:var(--qb-text-strong); font-weight:650; }
.muted { margin:3px 0 0; color:var(--qb-muted); font-size:12px; display:flex; align-items:center; gap:7px; }
.status-dot { width:7px; height:7px; border-radius:50%; background:#3fb67a; display:inline-block; }
.chat-tools { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.ghost-btn { height:36px; border:1px solid var(--qb-border); background:var(--qb-surface); color:var(--qb-text-soft); padding:8px 12px; border-radius:12px; cursor:pointer; font-size:12px; font-weight:600; display:inline-flex; align-items:center; gap:8px; white-space:nowrap; }
.ghost-btn:hover:not(:disabled) { background:var(--qb-surface-soft); border-color:var(--qb-border-accent); color:var(--qb-text-strong); }
.ghost-btn.danger:hover:not(:disabled) { background:var(--qb-danger-soft); border-color:var(--qb-danger-border); color:var(--qb-danger); }
.ghost-btn:disabled { opacity:.5; cursor:default; }
.history-toggle { display:none; }

.messages.study-buddy-scroll {
  flex: 1 1 0;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  scrollbar-gutter: stable;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: var(--qb-surface-soft);
  scroll-behavior: smooth;
}
.messages::-webkit-scrollbar { width:8px; }
.messages::-webkit-scrollbar-track { background:var(--qb-scrollbar-track); }
.messages::-webkit-scrollbar-thumb { background:var(--qb-scrollbar-thumb); border-radius:999px; border:2px solid transparent; }

.state-text { color:var(--qb-muted); font-size:13px; padding:10px 0; }
.empty-state { margin:auto; width:100%; max-width:640px; padding:10px 8px 6px; }
.empty-hero { display:flex; align-items:center; gap:18px; padding:18px 20px; border:1px solid var(--qb-border); background:linear-gradient(180deg, var(--qb-surface) 0%, var(--qb-surface-soft) 100%); border-radius:20px; margin-bottom:16px; }
.empty-illust { flex:0 0 110px; width:110px; height:124px; border-radius:20px; display:flex; align-items:center; justify-content:center; background:var(--qb-surface-soft); border:1px solid var(--qb-border-light); overflow:hidden; }
.empty-bot { display:block; width:100%; height:100%; max-width:100px; max-height:114px; object-fit:contain; }
.suggestions-label { margin:2px 0 9px; color:var(--qb-muted); font-size:11px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.empty-copy .eyebrow { margin:0 0 6px; font-size:11px; font-weight:700; letter-spacing:.05em; text-transform:uppercase; color:var(--qb-primary); }
.empty-state h3 { margin:0 0 6px; font-size:21px; color:var(--qb-text-strong); font-weight:700; letter-spacing:-0.01em; }
.empty-state p { margin:0; color:var(--qb-muted); line-height:1.65; font-size:13px; }
.suggestions { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:10px; }
.suggestion { border:1px solid var(--qb-border); background:var(--qb-surface); color:var(--qb-text); padding:11px 12px; border-radius:14px; cursor:pointer; font-size:13px; text-align:left; transition:all .15s ease; line-height:1.4; display:flex; align-items:center; gap:10px; }
.suggestion:hover { border-color:var(--qb-border-accent); background:var(--qb-surface-soft); color:var(--qb-primary-text); }
.sug-icon { width:28px; height:28px; border-radius:10px; background:var(--qb-surface-soft); color:var(--qb-primary); display:flex; align-items:center; justify-content:center; flex-shrink:0; border:1px solid var(--qb-border); }

.msg { display:flex; gap:10px; align-items:flex-start; }
.msg-user { justify-content:flex-end; }
.msg-assistant { justify-content:flex-start; }
.msg-avatar { width:28px; height:28px; border-radius:10px; background:var(--qb-surface-soft); color:var(--qb-primary); display:flex; align-items:center; justify-content:center; flex-shrink:0; margin-top:2px; border:1px solid var(--qb-border); }
.msg-bubble { max-width:min(78%, 760px); padding:13px 15px; border-radius:16px; line-height:1.7; font-size:13px; }
.msg-user .msg-bubble { background:var(--qb-bubble-own-gradient); color:var(--qb-bubble-text); border:1px solid var(--qb-bubble-border); border-bottom-right-radius:6px; box-shadow:var(--qb-bubble-shadow); }
.msg-assistant .msg-bubble { background:var(--qb-surface); color:var(--qb-text); border:1px solid var(--qb-border); border-top-left-radius:6px; }
.msg-meta { margin-bottom:6px; }
.msg-role { font-size:11px; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.msg-user .msg-role { color:var(--qb-bubble-text-muted); }
.msg-assistant .msg-role { color:var(--qb-muted); }
.msg-text { white-space:normal; word-break:break-word; }
.msg-text :deep(p) { margin:0 0 8px; }
.msg-text :deep(p:last-child) { margin-bottom:0; }
.msg-text :deep(.ans-heading) { font-size:11px; font-weight:700; color:var(--qb-muted); margin:12px 0 6px; text-transform:uppercase; letter-spacing:.04em; }
.msg-text :deep(.ans-heading:first-child) { margin-top:0; }
.msg-text :deep(.ans-list) { margin:4px 0 8px; padding-left:18px; }
.msg-text :deep(.ans-list li) { margin:5px 0; color:var(--qb-text-soft); }
.msg-text :deep(strong) { color:inherit; font-weight:650; }
.msg-attachment { margin-bottom:8px; }
.attach-link { display:inline-flex; align-items:center; gap:8px; color:inherit; text-decoration:none; font-size:12px; padding:6px 10px; border-radius:11px; background:var(--qb-bubble-card-bg); border:1px solid var(--qb-bubble-card-border); }
.msg-assistant .attach-link { background:var(--qb-surface-soft); border-color:var(--qb-border); color:var(--qb-primary-text); }

.sources, .links { margin-top:12px; padding-top:10px; border-top:1px solid var(--qb-border-light); }
.sources-title { font-size:11px; font-weight:700; color:var(--qb-muted); margin-bottom:8px; text-transform:uppercase; letter-spacing:.04em; display:flex; align-items:center; gap:8px; }
.source-pills { display:flex; flex-wrap:wrap; gap:8px; }
.source-pill { background:var(--qb-surface-soft); border:1px solid var(--qb-border); color:var(--qb-text-soft); padding:5px 9px; border-radius:999px; font-size:11px; }
.link-list { display:flex; flex-direction:column; gap:8px; }
.learn-link { display:inline-flex; gap:10px; align-items:flex-start; color:var(--qb-primary-text); text-decoration:none; font-size:12px; line-height:1.5; padding:8px 10px; border-radius:12px; background:var(--qb-surface-soft); border:1px solid var(--qb-border); }
.learn-link:hover { background:var(--qb-surface); border-color:var(--qb-border-accent); }
.learn-icon { width:20px; height:20px; border-radius:7px; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0; margin-top:1px; }
.learn-icon.yt { background:var(--qb-danger-soft); color:var(--qb-danger); }
.learn-icon.ref { background:var(--qb-surface); color:var(--qb-primary); }
.learn-label { word-break:break-word; }

.answer-actions { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.mini-btn { border:1px solid var(--qb-border); background:var(--qb-surface); color:var(--qb-text-soft); padding:6px 10px; border-radius:10px; font-size:11px; cursor:pointer; font-weight:600; }
.mini-btn:hover { background:var(--qb-surface-soft); border-color:var(--qb-border-accent); color:var(--qb-text-strong); }

.pending { min-width:90px; }
.typing { display:inline-flex; gap:5px; align-items:center; height:18px; }
.typing span { width:7px; height:7px; border-radius:50%; background:var(--qb-scrollbar-thumb); animation:blink 1.2s infinite ease-in-out; }
.typing span:nth-child(2){ animation-delay:.2s; }
.typing span:nth-child(3){ animation-delay:.4s; }
@keyframes blink { 0%,80%,100%{ opacity:.3; transform:translateY(0);} 40%{ opacity:1; transform:translateY(-2px);} }

.composer { padding:14px 18px 16px; border-top:1px solid var(--qb-border-light); background:transparent; flex-shrink:0; border-radius:0; }
.attach-preview { display:flex; align-items:center; justify-content:space-between; gap:10px; margin-bottom:10px; padding:8px 10px; background:var(--qb-surface-soft); border:1px solid var(--qb-border); border-radius:13px; }
.attach-preview-left { display:flex; align-items:center; gap:8px; color:var(--qb-primary-text); font-size:12px; min-width:0; }
.attach-name { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.attach-remove { border:none; background:transparent; color:var(--qb-muted); font-size:12px; cursor:pointer; padding:4px; font-weight:600; }
.attach-remove:hover { color:var(--qb-danger); }
.composer-box { display:flex; gap:8px; align-items:flex-end; border:1px solid var(--qb-border-strong); border-radius:16px; padding:6px 6px 6px 8px; background:var(--qb-input); transition:border-color .15s, box-shadow .15s; }
.composer-box:focus-within { border-color:var(--qb-primary); box-shadow:var(--qb-focus-ring); }
.file-input { display:none; }
.icon-btn { width:38px; height:38px; border:none; background:transparent; color:var(--qb-muted); border-radius:12px; display:flex; align-items:center; justify-content:center; cursor:pointer; flex-shrink:0; }
.icon-btn:hover:not(:disabled) { background:var(--qb-surface-soft); color:var(--qb-primary); }
.icon-btn:disabled { opacity:.5; cursor:default; }
.question-input { flex:1; resize:none; min-height:24px; max-height:120px; border:none; padding:9px 0; font-size:13px; line-height:1.5; font-family:inherit; color:var(--qb-text-strong); background:transparent; outline:none; }
.question-input::placeholder { color:var(--qb-muted); }
.send-btn { width:38px; height:38px; border:none; border-radius:12px; background:var(--qb-brand-gradient); color:var(--qb-on-brand); display:flex; align-items:center; justify-content:center; cursor:pointer; flex-shrink:0; }
.send-btn:disabled { background:var(--qb-border-strong); color:var(--qb-muted); cursor:default; }
.send-wait { font-weight:700; letter-spacing:1px; font-size:12px; }
.composer-actions { margin-top:8px; display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; }
.hint { font-size:11px; color:var(--qb-muted); }
.dot-sep { margin:0 4px; color:var(--qb-border-strong); }

.side-panel { display:flex; flex-direction:column; gap:12px; min-width:0; min-height:0; overflow-y:auto; padding:16px; border-left:1px solid var(--qb-border-light); background:transparent; border-radius:0; }
.side-panel::-webkit-scrollbar { width:6px; }
.side-panel::-webkit-scrollbar-thumb { background:var(--qb-scrollbar-thumb); border-radius:999px; }
.bot-card { display:flex; align-items:center; justify-content:center; min-height:0; padding:10px; background:var(--qb-surface-soft); border:1px solid var(--qb-border-light); border-radius:20px; overflow:hidden; flex:0 0 auto; }
.bot-gif { display:block; width:100%; max-width:220px; max-height:200px; height:auto; object-fit:contain; }
.info-card { padding:14px; background:var(--qb-surface-soft); border:1px solid var(--qb-border-light); border-radius:18px; }
.card-kicker { font-size:11px; font-weight:700; letter-spacing:.05em; text-transform:uppercase; color:var(--qb-muted); margin-bottom:10px; display:flex; align-items:center; gap:8px; }
.state-text.small { font-size:12px; padding:4px 0; }
.history-card-head { display:flex; align-items:flex-start; justify-content:space-between; gap:10px; margin-bottom:10px; }
.history-card-head .card-kicker { margin-bottom:0; }
.clear-history-btn { border:none; background:transparent; color:var(--qb-danger); font-size:11px; font-weight:600; cursor:pointer; padding:2px 0; white-space:nowrap; flex-shrink:0; }
.clear-history-btn:hover:not(:disabled) { text-decoration:underline; }
.clear-history-btn:disabled { opacity:.6; cursor:default; }
.history-card .history-list { display:flex; flex-direction:column; gap:6px; max-height:none; overflow-y:auto; flex:1; min-height:0; }
.history-card { display:flex; flex-direction:column; min-height:0; }
.history-card .history-list::-webkit-scrollbar { width:5px; }
.history-card .history-list::-webkit-scrollbar-thumb { background:var(--qb-scrollbar-thumb); border-radius:999px; }
.history-item { width:100%; text-align:left; border:1px solid var(--qb-border); background:var(--qb-surface); color:var(--qb-text-soft); border-radius:12px; padding:8px 9px; cursor:pointer; font-size:12px; }
.history-item:hover { border-color:var(--qb-border-accent); background:var(--qb-surface-soft); color:var(--qb-primary-text); }
.history-q { display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.history-time { display:block; margin-top:3px; color:var(--qb-muted); font-size:10px; }

/* Mobile history drawer */
.history-drawer { position:absolute; inset:0; z-index:8; display:flex; flex-direction:column; background:var(--qb-surface); border-radius:0; }
.drawer-head { display:flex; align-items:center; justify-content:space-between; gap:12px; padding:14px 16px; border-bottom:1px solid var(--qb-border-light); background:var(--qb-surface); }
.drawer-title { font-size:14px; font-weight:650; color:var(--qb-text-strong); }
.drawer-actions { display:flex; align-items:center; gap:10px; }
.drawer-close { width:30px; height:30px; border:1px solid var(--qb-border); background:var(--qb-surface-soft); color:var(--qb-muted); border-radius:10px; cursor:pointer; font-size:18px; line-height:1; }
.drawer-body { flex:1; min-height:0; overflow-y:auto; padding:12px 14px 16px; display:flex; flex-direction:column; gap:8px; }

@media (max-width: 1200px) {
  .layout { grid-template-columns: minmax(0, 1fr) 250px; }
}
@media (max-width: 900px) {
  .layout { grid-template-columns: 1fr; }
  .side-panel { display:none; }
  .history-toggle { display:inline-flex; }
  .header-bot { display:block; }
  .page-header { flex-wrap:nowrap; }
  .header-left { min-width:0; flex:1; }
}
@media (max-width: 800px) {
  .doubt-page { padding:14px 16px 16px; }
  .empty-hero { flex-direction:column; align-items:flex-start; }
  .suggestions { grid-template-columns:1fr; }
  .chat-head { padding:12px 14px; gap:10px; flex-wrap:wrap; }
  .chat-tools { margin-left:auto; }
}
@media (max-width: 640px) {
  .doubt-page {
    padding:
      calc(10px + env(safe-area-inset-top, 0px))
      calc(12px + env(safe-area-inset-right, 0px))
      calc(12px + env(safe-area-inset-bottom, 0px))
      calc(12px + env(safe-area-inset-left, 0px));
  }
  .ask-shell { --outer-radius: 22px; }
  h1 { font-size:20px; }
  .page-header { padding:12px 12px 10px; gap:8px; flex-wrap:wrap; }
  .header-left { min-width:0; }
  .title-row > div:last-child { min-width:0; }
  .header-badges { display:none; }
  .chat-head, .messages, .composer { padding-left:12px; padding-right:12px; }
  .messages.study-buddy-scroll { padding-top:14px; padding-bottom:14px; }
  .msg-bubble { max-width:92%; }
  .composer-actions { flex-direction:column; align-items:flex-start; }
  .empty-illust { flex-basis:84px; width:84px; height:96px; border-radius:16px; }
  .empty-bot { max-width:74px; max-height:86px; }
  .side-panel .bot-gif { max-width: 96px; max-height: 88px; }
  .side-panel { padding: 8px 12px; }
}
@media (max-width: 520px) {
  .chat-tools { gap:6px; }
  .chat-tools .ghost-btn { width:36px; padding:0; justify-content:center; }
  .chat-tools .ghost-btn span { display:none; }
  .page-header p { font-size:11px; }
  .header-badge { height:27px; padding:4px 9px; font-size:10px; }
  .title-icon { width:34px; height:34px; }
  .header-bot { width:38px; height:42px; }
  .header-actions { gap:8px; margin-left:auto; }
}

.page-subtitle { margin: 8px 0 0; color: var(--muted); font-size: 13px; }
.header-left :deep(.portal-menu-button), .page-header :deep(.portal-menu-button) {
  width: 36px; height: 36px; min-width: 36px; min-height: 36px; flex: 0 0 36px; font-size: 18px;
}
</style>
