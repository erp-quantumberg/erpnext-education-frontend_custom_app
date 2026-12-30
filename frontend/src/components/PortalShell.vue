<template>
  <div
    class="portal-shell"
    v-bind:class="{ 'portal-shell-embedded': isEmbedded, 'portal-shell-embedded-page': isEmbeddedDashboard }"
  >
    <Sidebar v-if="!isEmbedded" ref="portalSidebar" />
    <MobileAppHeader v-if="!isEmbedded" />
    <MobileBottomBar v-if="!isEmbedded" />

    <main
      class="portal-content"
      v-bind:class="contentClass"
    >
      <div class="portal-content-inner">
        <div
          v-if="routeLoading"
          class="portal-route-loading"
          role="status"
          aria-live="polite"
        >
          <span class="portal-route-spinner" aria-hidden="true"></span>
          <span>Loading</span>
        </div>

        <router-view v-slot="{ Component }">
          <component v-bind:is="Component" />
        </router-view>
      </div>
    </main>
  </div>
</template>

<script>
import Sidebar from '@/components/Sidebar.vue'
import MobileAppHeader from '@/components/MobileAppHeader.vue'
import MobileBottomBar from '@/components/MobileBottomBar.vue'

export default {
  name: 'PortalShell',
  components: {
    Sidebar,
    MobileAppHeader,
    MobileBottomBar,
  },
  provide() {
    var self = this
    return {
      togglePortalMenu: function() {
        var sidebar = self.$refs.portalSidebar
        if (sidebar && sidebar.toggleMobileMenu) {
          sidebar.toggleMobileMenu()
        }
      },
      isEmbeddedDashboard: function() {
        return self.isEmbeddedDashboard
      },
    }
  },
  data() {
    return {
      routeLoading: false,
      removeBeforeHook: null,
      removeAfterHook: null,
    }
  },
  computed: {
    isEmbedded() {
      return this.$route.query.embed === '1' || (typeof window !== 'undefined' && window.self !== window.top)
    },
    isMessages() {
      return this.$route.name === 'Messages'
    },
    isEmbeddedDashboard() {
      return this.isEmbedded && !this.isMessages
    },
    contentClass() {
      var classes = []
      if (this.$route.name === 'Messages' || this.$route.meta.fixed) {
        classes.push('portal-content-fixed')
      }
      if (this.isEmbedded) {
        classes.push('portal-content-embedded')
      }
      return classes
    },
  },
  watch: {
    $route: function () {
      this.syncEmbeddedDocument()
    },
  },
  mounted() {
    var self = this
    document.body.classList.add('student-portal')
    this.hideFrontendBot()
    this._botObserver = new MutationObserver(function() { self.hideFrontendBot() })
    this._botObserver.observe(document.body, { childList: true, subtree: true })
    this.syncEmbeddedDocument()
    this.removeBeforeHook = this.$router.beforeEach(function () {
      self.routeLoading = true
      return true
    })
    this.removeAfterHook = this.$router.afterEach(function () {
      self.routeLoading = false
    })
  },
  methods: {
    hideFrontendBot() {
      var nodes = document.querySelectorAll('[class*="qagent"], [id*="qagent"], .frappe-assistant-widget, .assistant-widget, #frappe-assistant')
      nodes.forEach(function(node) {
        if (node && node.style) {
          node.style.setProperty('display', 'none', 'important')
        }
      })
    },
    syncEmbeddedDocument() {
      var root = document.documentElement
      if (this.isEmbeddedDashboard) {
        root.setAttribute('data-embedded-dashboard', '1')
      } else {
        root.removeAttribute('data-embedded-dashboard')
      }
    },
  },
  beforeUnmount() {
    document.body.classList.remove('student-portal')
    if (this._botObserver) {
      this._botObserver.disconnect()
      this._botObserver = null
    }
    document.documentElement.removeAttribute('data-embedded-dashboard')
    if (this.removeBeforeHook) {
      this.removeBeforeHook()
    }
    if (this.removeAfterHook) {
      this.removeAfterHook()
    }
  },
}
</script>
