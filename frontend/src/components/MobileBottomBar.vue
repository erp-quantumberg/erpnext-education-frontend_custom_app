<template>
  <nav
    v-if="studentMode && !embedded"
    class="mobile-bottom-bar"
    aria-label="Primary navigation"
  >
    <span
      class="mobile-bottom-highlight"
      :class="{ 'is-visible': activeIndex >= 0 }"
      :style="highlightStyle"
      aria-hidden="true"
    ></span>
    <router-link
      v-for="(item, index) in items"
      :key="item.to"
      :to="item.to"
      class="mobile-bottom-item"
      :class="{ 'mobile-bottom-item-active': index === activeIndex }"
      :aria-label="item.label"
      :title="item.label"
    >
      <span class="mobile-bottom-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path v-for="(d, idx) in item.paths" :key="idx" :d="d" />
        </svg>
      </span>
      <span class="mobile-bottom-label">{{ item.label }}</span>
    </router-link>
  </nav>
</template>

<script>
import { getContext, portalMode } from '@/lib/context'

export default {
  name: 'MobileBottomBar',
  inject: {
    isEmbeddedDashboard: {
      default: function() { return false },
    },
  },
  data() {
    return {
      studentMode: false,
      items: [
        { to: '/', label: 'Home', paths: ['m3 10.5 9-7 9 7', 'M5.5 9.5V20h13V9.5', 'M9.5 20v-6h5v6'] },
        { to: '/timetable', label: 'Schedule', paths: ['M3 5.5h18v15H3z', 'M8 3v4M16 3v4M3 10h18', 'M8 14h3M13 14h3M8 17.5h3'] },
        { to: '/grades', label: 'Grades', paths: ['M7 4h7l4 4v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z', 'M14 4v4h4', 'm9 13.5 1.8 1.8L15 11'] },
        { to: '/fees', label: 'Fees', paths: ['M12 3v18', 'M16 7.5c0-1.93-1.79-3.5-4-3.5S8 5.57 8 7.5 9.79 11 12 11s4 1.57 4 3.5S14.21 18 12 18s-4-1.57-4-3.5'] },
        { to: '/attendance', label: 'Attendance', paths: ['M8 3v3M16 3v3M4 9h16', 'M3 5h18v16H3z', 'm9 14.5 2 2 4-4.5'] },
        { to: '/doubts', label: 'Ask Doubt', paths: ['M4 19.5A2.5 2.5 0 0 1 6.5 17H20', 'M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z', 'M9 9h2.2a2 2 0 1 1-1.6 3.2V13.5M14 9h2M14 12h2'] },
      ],
    }
  },
  computed: {
    embedded() {
      var fn = this.isEmbeddedDashboard
      var embeddedFrame = typeof window !== 'undefined' && window.self !== window.top
      return embeddedFrame || (fn && fn()) || (typeof this.$route !== 'undefined' && this.$route.query.embed === '1')
    },
    activeIndex() {
      var path = (this.$route && this.$route.path) || '/'
      for (var i = 0; i < this.items.length; i++) {
        var to = this.items[i].to
        if (to === '/') {
          if (path === '/' || path === '') return i
        } else if (path === to || path.indexOf(to + '/') === 0) {
          return i
        }
      }
      return -1
    },
    highlightStyle() {
      var count = this.items.length || 1
      var idx = this.activeIndex < 0 ? 0 : this.activeIndex
      return {
        width: 'calc((100% - (var(--bar-pad, 8px) * 2)) / ' + count + ')',
        transform: 'translateX(calc(' + idx + ' * 100%))',
      }
    },
  },
  mounted() {
    var self = this
    getContext().then(function(ctx) {
      self.studentMode = portalMode(ctx) === 'student'
    }).catch(function() {
      self.studentMode = false
    })
  },
}
</script>

<style scoped>
.mobile-bottom-bar { display: none; }

@media (max-width: 1023px) {
  .mobile-bottom-bar {
    --bar-pad: 8px;
    position: fixed;
    z-index: 9000;
    left: 12px;
    right: 12px;
    bottom: calc(12px + env(safe-area-inset-bottom, 0px));
    height: 60px;
    box-sizing: border-box;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    gap: 2px;
    padding: 5px var(--bar-pad);
    border: 1px solid rgba(255, 255, 255, 0.72);
    border-radius: 999px;
    background: rgba(235, 238, 245, 0.22);
    -webkit-backdrop-filter: blur(6px) saturate(130%);
    backdrop-filter: blur(6px) saturate(130%);
    box-shadow:
      0 8px 24px rgba(0, 0, 0, 0.14),
      inset 1px 1px 0 rgba(255, 255, 255, 0.82),
      inset -1px -1px 0 rgba(255, 255, 255, 0.38),
      inset 0 -1px 0 rgba(0, 0, 0, 0.06);
    color: var(--qb-text, #321247);
    overflow: hidden;
    isolation: isolate;
  }

  html[data-theme="dark"] .mobile-bottom-bar {
    border-color: rgba(255, 255, 255, 0.22);
    background: rgba(30, 30, 40, 0.28);
    box-shadow:
      0 8px 24px rgba(0, 0, 0, 0.28),
      inset 1px 1px 0 rgba(255, 255, 255, 0.28),
      inset -1px -1px 0 rgba(255, 255, 255, 0.12),
      inset 0 -1px 0 rgba(0, 0, 0, 0.18);
  }

  .mobile-bottom-highlight {
    position: absolute;
    top: 5px;
    bottom: 5px;
    left: var(--bar-pad, 8px);
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.26);
    border: 1px solid rgba(255, 255, 255, 0.78);
    box-shadow:
      inset 1px 1px 0 rgba(255, 255, 255, 0.92),
      inset -1px -1px 0 rgba(255, 255, 255, 0.35),
      inset 0 -1px 0 rgba(0, 0, 0, 0.05);
    opacity: 0;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.18s ease;
    pointer-events: none;
    z-index: 0;
  }
  .mobile-bottom-highlight.is-visible { opacity: 1; }

  html[data-theme="dark"] .mobile-bottom-highlight {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.28);
    box-shadow:
      inset 1px 1px 0 rgba(255, 255, 255, 0.35),
      inset -1px -1px 0 rgba(255, 255, 255, 0.1),
      inset 0 -1px 0 rgba(0, 0, 0, 0.14);
  }

  body.messages-chat-open .mobile-bottom-bar,
  body.sidebar-mobile-open .mobile-bottom-bar,
  html[data-embedded-dashboard="1"] .mobile-bottom-bar {
    display: none !important;
  }

  .mobile-bottom-item {
    position: relative;
    z-index: 1;
    flex: 1 1 0;
    min-width: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    padding: 6px 2px 5px;
    border-radius: 999px;
    background: transparent;
    color: #5f6673;
    text-decoration: none;
    -webkit-tap-highlight-color: transparent;
    transition: color 0.2s ease;
  }
  html[data-theme="dark"] .mobile-bottom-item {
    color: #d2d7e2;
  }

  .mobile-bottom-icon {
    width: 22px;
    height: 22px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
  }
  .mobile-bottom-icon svg {
    width: 22px;
    height: 22px;
    display: block;
    shape-rendering: geometricPrecision;
  }

  .mobile-bottom-label {
    font-size: 10px;
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
    text-rendering: optimizeLegibility;
  }

  .mobile-bottom-item-active {
    color: var(--qb-primary-text, #453d89);
  }
  .mobile-bottom-item-active .mobile-bottom-icon {
    color: var(--qb-primary-text, #453d89);
  }
  html[data-theme="dark"] .mobile-bottom-item-active,
  html[data-theme="dark"] .mobile-bottom-item-active .mobile-bottom-icon {
    color: #d9d0f6;
  }
}

@media (max-width: 380px) {
  .mobile-bottom-bar { --bar-pad: 6px; padding: 5px var(--bar-pad); left: 10px; right: 10px; }
  .mobile-bottom-highlight { top: 5px; bottom: 5px; }
  .mobile-bottom-item { padding: 6px 1px 5px; }
  .mobile-bottom-label { font-size: 9px; }
  .mobile-bottom-icon svg { width: 20px; height: 20px; }
}

@media (min-width: 1024px) {
  .mobile-bottom-bar { display: none !important; }
}
</style>
