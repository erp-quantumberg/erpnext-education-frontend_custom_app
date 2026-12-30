<template>
  <button
    v-if="!embeddedDashboard"
    type="button"
    class="portal-menu-button"
    aria-label="Open menu"
    v-on:click="onClick"
  >
    <span class="portal-menu-icon" aria-hidden="true">☰</span>
  </button>
</template>

<script>
export default {
  name: 'PortalMenuButton',
  inject: {
    togglePortalMenu: {
      default: null,
    },
    isEmbeddedDashboard: {
      default: function() { return false },
    },
  },
  computed: {
    embeddedDashboard() {
      var fn = this.isEmbeddedDashboard
      if (fn && fn()) {
        return true
      }
      return false
    },
  },
  methods: {
    onClick() {
      if (this.togglePortalMenu) {
        this.togglePortalMenu()
      }
    },
  },
}
</script>

<style scoped>
.portal-menu-button {
  display: none;
  flex: 0 0 42px;
  width: 42px;
  height: 42px;
  min-width: 42px;
  min-height: 42px;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;
  background: var(--qb-surface, #ffffff);
  color: #111111;
  box-shadow: none;
  cursor: pointer;
  font-size: 20px;
  line-height: 1;
  padding: 0;
  margin: 0;
}

.portal-menu-button:hover {
  background: #f3f4f6;
}

html[data-theme="dark"] .portal-menu-button {
  border-color: #333333;
  background: #181818;
  color: #ffffff;
}

html[data-theme="dark"] .portal-menu-button:hover {
  background: #242424;
}

.portal-menu-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

@media (max-width: 1023px) {
  .portal-menu-button {
    display: inline-flex;
  }

  body.messages-chat-open .portal-menu-button,
  html[data-embedded-dashboard="1"] .portal-menu-button {
    display: none;
  }
}

@media (min-width: 1024px) {
  .portal-menu-button {
    display: none;
  }
}
</style>
