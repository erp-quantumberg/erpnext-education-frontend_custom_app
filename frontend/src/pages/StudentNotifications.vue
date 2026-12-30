<template>
  <div class="student-notifications-page">
    <main class="main-content">
      <header class="page-header page-top-safe">
        <PortalMenuButton />
        <div class="header-copy">
          <div class="title-row">
            <div class="title-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none">
                <path d="M12 4a4 4 0 0 0-4 4v2.5l-1.5 2.5h11L16 10.5V8a4 4 0 0 0-4-4Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
                <path d="M9.5 17a2.7 2.7 0 0 0 5 0" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
              </svg>
            </div>
            <h1>Notifications</h1>
          </div>
          <p class="page-subtitle">Updates about your classes, attendance, fees, leave and grades.</p>
        </div>
        <div class="header-actions">
          <button
            v-if="unreadCount"
            class="mark-all-button"
            type="button"
            :disabled="markingAll"
            @click="markAllRead"
          >
            {{ markingAll ? 'Updating...' : 'Mark all as read' }}
          </button>

        </div>
      </header>

      <div v-if="error" class="error-box" role="alert">
        <div>
          <strong>Unable to load notifications</strong>
          <p>{{ error }}</p>
        </div>
        <button type="button" @click="loadNotifications">Try again</button>
      </div>

      <div v-if="loading && !records.length" class="loading-state" role="status">
        <span class="loader"></span>
        <span>Loading notifications...</span>
      </div>

      <section v-else-if="records.length" class="notifications-section" aria-label="Your notifications">
        <div class="list-heading">
          <span>{{ records.length }} recent updates</span>
          <span v-if="unreadCount" class="unread-summary">{{ unreadCount }} unread</span>
        </div>

        <article
          v-for="notification in records"
          :key="notification.name"
          class="notification-row"
          :class="{ 'is-unread': !notification.read }"
        >
          <span class="unread-marker" :class="{ visible: !notification.read }" aria-hidden="true"></span>
          <div class="notification-copy">
            <div class="notification-heading">
              <h2>{{ notification.title }}</h2>
              <span class="category-label">{{ notification.category }}</span>
            </div>
            <p class="notification-description">{{ notification.description || 'There are no additional details.' }}</p>
            <div class="notification-meta">
              <time :datetime="notification.creation">{{ formatTimestamp(notification.creation) }}</time>
              <span>{{ notification.read ? 'Read' : 'Unread' }}</span>
            </div>
          </div>
          <div class="notification-actions">
            <router-link
              v-if="notification.destination"
              :to="notification.destination"
              class="open-link"
            >
              Open
            </router-link>
            <button
              v-if="!notification.read"
              type="button"
              class="read-button"
              :disabled="busyNotification === notification.name"
              @click="markRead(notification)"
            >
              {{ busyNotification === notification.name ? 'Saving...' : 'Mark read' }}
            </button>
          </div>
        </article>
      </section>

      <section v-else-if="!error" class="empty-state">
        <div class="empty-icon" aria-hidden="true">◉</div>
        <h2>You're all caught up</h2>
        <p>New student updates will appear here.</p>
      </section>
    </main>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { apiGet, apiPost } from '@/lib/api'
import PortalMenuButton from '@/components/PortalMenuButton.vue'

const records = ref([])
const unreadCount = ref(0)
const loading = ref(true)
const error = ref('')
const markingAll = ref(false)
const busyNotification = ref('')

async function loadNotifications() {
  loading.value = true
  error.value = ''

  try {
    const result = await apiGet(
      '/api/method/frontend_custom_app.api.student_notifications.get_student_notifications'
    )
    records.value = Array.isArray(result?.notifications) ? result.notifications : []
    unreadCount.value = Number(result?.unread_count) || 0
  } catch (requestError) {
    error.value = requestError.message || 'Please try again.'
  } finally {
    loading.value = false
  }
}

async function markRead(notification) {
  if (busyNotification.value) return

  busyNotification.value = notification.name
  error.value = ''

  try {
    await apiPost(
      '/api/method/frontend_custom_app.api.student_notifications.mark_student_notification_read',
      { notification_name: notification.name }
    )
    notification.read = true
    unreadCount.value = Math.max(0, unreadCount.value - 1)
    window.dispatchEvent(new Event('student-notifications-updated'))
  } catch (requestError) {
    error.value = requestError.message || 'Unable to update this notification.'
  } finally {
    busyNotification.value = ''
  }
}

async function markAllRead() {
  if (markingAll.value || !unreadCount.value) return

  markingAll.value = true
  error.value = ''

  try {
    await apiPost(
      '/api/method/frontend_custom_app.api.student_notifications.mark_all_student_notifications_read'
    )
    records.value.forEach(notification => {
      notification.read = true
    })
    unreadCount.value = 0
    window.dispatchEvent(new Event('student-notifications-updated'))
  } catch (requestError) {
    error.value = requestError.message || 'Unable to update notifications.'
  } finally {
    markingAll.value = false
  }
}

function formatTimestamp(value) {
  if (!value) return ''
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}

onMounted(loadNotifications)
</script>

<style scoped>
.student-notifications-page {
  min-height: 100vh;
  color: var(--qb-text, #20213a);
  background: var(--qb-canvas, #f6f7fb);
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.main-content {
  width: calc(100% - 255px);
  height: 100%;
  margin-left: 255px;
  overflow-y: auto;
  overflow-x: hidden;
  scroll-behavior: smooth;
  padding: 34px 38px 50px;
}

.page-header {
  display: flex;
  justify-content: flex-start;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 14px 24px;
  margin-bottom: 28px;
  min-width: 0;
}

.page-header .header-copy {
  flex: 1 1 180px;
  min-width: 0;
}
.page-header .title-row { display:flex; align-items:center; gap:12px; min-width:0; }
.page-header .title-icon { width:46px; height:46px; flex:0 0 46px; display:grid; place-items:center; border-radius:12px; background:var(--qb-surface-soft,#f8f5fa); color:var(--qb-primary-text,#453d89); }
.page-header h1 {
  margin: 0;
  font-size: clamp(24px, 3vw, 30px);
  font-weight: 800;
  line-height: 1.15;
  letter-spacing: -0.02em;
  color: var(--qb-text-strong, #1e1b33);
}
.page-header .page-subtitle { margin: 8px 0 0; max-width: 680px; color: var(--qb-muted, #64748b); font-size: 14px; line-height: 1.5; }
.page-header > :deep(.portal-menu-button) { flex: 0 0 auto; order: -1; }
.page-header .header-actions { margin-left: auto; display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
@media (max-width: 1023px) {
  .page-header {
    display: grid !important;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: start;
    gap: 10px 12px;
  }
  .page-header > :deep(.portal-menu-button) { grid-column: 1; grid-row: 1; margin-top: 2px; }
  .page-header > .header-copy { grid-column: 2; grid-row: 1; min-width: 0; }
  .page-header .header-actions { grid-column: 1 / -1; width: 100%; margin-left: 0; }
}
@media (max-width: 768px) {
  .page-header .title-icon { width: 40px; height: 40px; flex-basis: 40px; }
  .page-header h1 { font-size: 22px; white-space: normal; }
  .page-header .page-subtitle { margin-left: 0; font-size: 13px; }
}

.breadcrumb {
  display: flex;
  gap: 9px;
  align-items: center;
  color: var(--qb-muted, #7a7a91);
  font-size: 12px;
}

.breadcrumb span {
  color: var(--qb-muted, #b8b8c5);
}

h1 {
  margin: 9px 0 5px;
  color: var(--qb-text, #20213a);
  font-size: 27px;
}

.page-header p,
.notification-description,
.empty-state p {
  margin: 0;
  color: var(--qb-muted, #77778d);
  line-height: 1.55;
}

.header-actions,
.notification-actions {
  display: flex;
  align-items: center;
  gap: 9px;
}

.header-actions {
  flex-wrap: wrap;
  min-width: 0;
}

.mark-all-button,
.read-button,
.error-box button {
  min-height: 38px;
  padding: 8px 14px;
  border: 1px solid var(--qb-border, #e5e5ed);
  border-radius: 10px;
  color: var(--qb-text, #45455e);
  background: var(--qb-surface, #fff);
  font: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}
.read-button:hover:not(:disabled),
.error-box button:hover:not(:disabled) { background: var(--qb-surface-soft, #faf8fc); border-color: var(--qb-border-accent, #d8cef4); }



.mark-all-button {
  color: #4a4bd0;
  border-color: #d9d8f4;
}

button:disabled {
  cursor: wait;
  opacity: 0.65;
}

.spinning {
  animation: spin 0.8s linear infinite;
}

.notifications-section {
  border: 1px solid var(--qb-border, #e7e7ef);
  border-radius: 16px;
  background: var(--qb-surface, #fff);
  overflow: hidden;
  box-shadow: 0 8px 24px -18px rgba(35, 30, 60, 0.18);
}

.list-heading {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  color: var(--qb-muted, #77778d);
  font-size: 12px;
  background: var(--qb-surface-soft, #faf8fc);
  border-bottom: 1px solid var(--qb-border, #e7e7ef);
}

.unread-summary {
  color: var(--qb-primary, #4a4bd0);
  font-weight: 700;
}

.notification-row {
  display: grid;
  grid-template-columns: 10px minmax(0, 1fr) auto;
  align-items: start;
  gap: 16px;
  padding: 18px 18px;
  border-bottom: 1px solid var(--qb-border-light, #ececf2);
  background: var(--qb-surface, #fff);
  transition: background-color 0.15s ease;
}
.notification-row:last-child { border-bottom: none; }
.notification-row:hover { background: var(--qb-surface-soft, #faf8fc); }

.notification-row.is-unread {
  background: color-mix(in srgb, var(--qb-surface-soft, #faf8fc) 72%, var(--qb-surface, #fff));
}

.unread-marker {
  width: 8px;
  height: 8px;
  margin-top: 8px;
  border-radius: 50%;
  background: var(--qb-primary, #5b5ce2);
  opacity: 0;
  box-shadow: 0 0 0 4px rgba(91, 92, 226, 0.08);
}

.unread-marker.visible {
  opacity: 1;
}

.notification-copy,
.notification-heading,
.notification-meta {
  min-width: 0;
}

.notification-heading {
  display: flex;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 8px 12px;
}

.notification-heading h2 {
  min-width: 0;
  margin: 0;
  color: var(--qb-text, #24243c);
  font-size: 15px;
  line-height: 1.45;
  overflow-wrap: anywhere;
}

.category-label {
  flex: 0 0 auto;
  padding: 3px 7px;
  border-radius: 5px;
  color: #4a4bd0;
  background: var(--qb-surface-soft, #eeeeff);
  font-size: 10px;
  font-weight: 700;
}

.notification-description {
  margin-top: 7px;
  color: var(--qb-text, #55556c);
  font-size: 13px;
  overflow-wrap: anywhere;
}

.notification-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  margin-top: 10px;
  color: var(--qb-muted, #88889b);
  font-size: 11px;
}

.notification-actions {
  justify-content: flex-end;
  flex-wrap: wrap;
}

.open-link {
  color: #4a4bd0;
  font-size: 12px;
  font-weight: 700;
  text-decoration: none;
}

.open-link:hover {
  text-decoration: underline;
}

.read-button {
  min-height: 34px;
  padding: 6px 9px;
  font-size: 11px;
}

.error-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
  padding: 14px 16px;
  border: 1px solid var(--qb-danger-border, #fecaca);
  border-radius: 8px;
  color: #991b1b;
  background: #fff7f7;
}

.error-box p {
  margin: 4px 0 0;
  overflow-wrap: anywhere;
}

.error-box button {
  flex: 0 0 auto;
}

.loading-state,
.empty-state {
  display: grid;
  justify-items: center;
  gap: 10px;
  padding: 70px 20px;
  color: var(--qb-muted, #77778d);
  text-align: center;
}

.loader {
  width: 24px;
  height: 24px;
  border: 2px solid #deddf5;
  border-top-color: var(--qb-primary-text, #5b5ce2);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.empty-icon {
  display: grid;
  width: 46px;
  height: 46px;
  place-items: center;
  border-radius: 50%;
  color: var(--qb-primary-text, #5b5ce2);
  background: var(--qb-surface-soft, #eeeeff);
  font-size: 20px;
}

.empty-state h2 {
  margin: 4px 0 0;
  color: var(--qb-text, #24243c);
  font-size: 17px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 1024px) {
  .main-content {
    width: 100%;
    margin-left: 0;
    padding: 76px 24px 40px;
  }
}

@media (max-width: 640px) {
  .main-content {
    padding: 72px 16px 32px;
  }

  .page-header {
    align-items: stretch;
    flex-direction: column;
    gap: 16px;
  }

  .header-actions {
    width: 100%;
  }

  .header-actions button {
    flex: 1 1 0;
  }

  .notification-row {
    grid-template-columns: 8px minmax(0, 1fr);
    gap: 10px;
    padding: 16px 10px;
  }

  .notification-actions {
    grid-column: 2;
    justify-content: flex-start;
  }
}

@media (max-width: 360px) {
  .main-content {
    padding-right: 12px;
    padding-left: 12px;
  }

  .notification-heading h2 {
    font-size: 14px;
  }
}


/* polish */
.mark-all-button { color: var(--qb-primary-text, #453d89); border-color: var(--qb-border, #d9d8f4); background: var(--qb-surface, #fff); }
.mark-all-button:hover:not(:disabled) { background: var(--qb-surface-soft, #faf8fc); }
.category-label { color: var(--qb-primary-text, #453d89); background: var(--qb-surface-soft, #eeeeff); border: 1px solid var(--qb-border, #e7e7ef); }
.notification-row.is-unread { background: color-mix(in srgb, var(--qb-primary, #5b5ce2) 6%, var(--qb-surface, #fff)); }
.open-link { color: var(--qb-primary-text, #453d89); font-weight: 700; font-size: 13px; text-decoration: none; }
.open-link:hover { text-decoration: underline; }

html[data-theme="dark"] .notifications-section { box-shadow: none; }
html[data-theme="dark"] .notification-row:hover { background: rgba(255,255,255,0.03); }
html[data-theme="dark"] .notification-row.is-unread { background: rgba(124,110,230,0.10); }
html[data-theme="dark"] .category-label { background: rgba(124,110,230,0.16); color: #d8d0ff; border-color: rgba(124,110,230,0.25); }
html[data-theme="dark"] .mark-all-button,
html[data-theme="dark"] .read-button,
html[data-theme="dark"] .error-box button { background: var(--qb-surface-soft, #1b1826); color: var(--qb-text, #f8f6fc); border-color: var(--qb-border, #2d2938); }

@media (max-width: 768px) {
  .notification-row { grid-template-columns: 8px minmax(0,1fr); gap: 12px; padding: 16px 14px; }
  .notification-actions { grid-column: 2; justify-content: flex-start; }
  .notification-heading h2 { font-size: 14px; }
}

</style>
