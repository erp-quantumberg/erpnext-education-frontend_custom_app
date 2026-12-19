<template>
  <div
    v-if="enabled"
    class="language-translator notranslate goog-te-no-translate"
    :class="{ 'is-open': open }"
    translate="no"
  >
    <select
      v-model="language"
      class="language-translator-select notranslate"
      :aria-label="label"
      :title="label"
      translate="no"
      @change="changeLanguage"
    >
      <option
        v-for="option in options"
        :key="option"
        :value="option"
      >
        {{ languageLabel(option) }}
      </option>
    </select>

    <button
      type="button"
      class="language-translator-button notranslate"
      :aria-label="label"
      :title="label"
      aria-haspopup="menu"
      :aria-expanded="open ? 'true' : 'false'"
      translate="no"
      @click.stop="toggleMenu"
    >
      <svg class="language-translator-globe" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
        <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.7" />
        <path d="M3 12h18M12 3c2.5 2.7 2.5 15.3 0 18M12 3c-2.5 2.7-2.5 15.3 0 18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
      </svg>
      <svg class="language-translator-caret" viewBox="0 0 12 8" aria-hidden="true" focusable="false">
        <path d="M1 1.75 6 6.25 11 1.75" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </button>

    <div
      v-if="open"
      class="language-translator-menu notranslate"
      role="menu"
      :aria-label="label"
      translate="no"
    >
      <button
        v-for="option in options"
        :key="option"
        type="button"
        role="menuitem"
        class="language-translator-option"
        :class="{ 'is-active': option === language }"
        @click="selectLanguage(option)"
      >
        {{ languageLabel(option) }}
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'LanguageTranslator',

  emits: ['open-change'],

  data() {
    return {
      enabled: false,
      options: [],
      language: 'en',
      label: 'Select Language',
      open: false,
      onLanguageChange: null,
      onTranslatorReady: null,
      retryTimers: [],
    }
  },

  mounted() {
    var self = this

    this.onLanguageChange = function(event) {
      if (event.detail && event.detail.language) {
        self.language = event.detail.language
      }
    }

    this.onTranslatorReady = function() {
      self.loadLanguages()
    }

    // The portal bootstrap (frontend_custom_app student_portal_translator.js)
    // may define the translator API after this component mounts. Listen on
    // both this window and the parent frame, and fall back to a few retries.
    this.listenerTargets().forEach(function(target) {
      target.addEventListener('backend-dashboard-language-change', self.onLanguageChange)
      target.addEventListener('backend-dashboard-translator-ready', self.onTranslatorReady)
    })

    this.loadLanguages()
    ;[800, 2000, 4000, 8000].forEach(function(wait) {
      self.retryTimers.push(
        window.setTimeout(function() {
          if (!self.enabled) {
            self.loadLanguages()
          }
        }, wait)
      )
    })

    document.addEventListener('pointerdown', this.onDocumentPointerDown, true)
    document.addEventListener('keydown', this.onDocumentKeyDown, true)
  },

  beforeUnmount() {
    var self = this

    this.listenerTargets().forEach(function(target) {
      if (self.onLanguageChange) {
        target.removeEventListener('backend-dashboard-language-change', self.onLanguageChange)
      }
      if (self.onTranslatorReady) {
        target.removeEventListener('backend-dashboard-translator-ready', self.onTranslatorReady)
      }
    })

    this.retryTimers.forEach(function(timer) {
      window.clearTimeout(timer)
    })
    this.retryTimers = []

    document.removeEventListener('pointerdown', this.onDocumentPointerDown, true)
    document.removeEventListener('keydown', this.onDocumentKeyDown, true)
  },

  methods: {
    listenerTargets() {
      var targets = [window]
      try {
        if (window.top && window.top !== window) {
          targets.push(window.top)
        }
      } catch (error) {
        // Cross-origin parent: this window only.
      }
      return targets
    },

    translator() {
      var api = null
      try {
        api = (window.top && window.top.backendDashboardLanguageTranslator) || null
      } catch (error) {
        api = null
      }
      return api || window.backendDashboardLanguageTranslator || null
    },

    async loadLanguages() {
      var api = this.translator()
      if (!api || typeof api.getSettings !== 'function') return

      try {
        var settings = await api.getSettings()
        if (!settings || !settings.enabled) return

        this.options = Array.isArray(settings.languages) ? settings.languages : []
        this.language = typeof api.currentLanguage === 'function'
          ? api.currentLanguage(settings)
          : (this.options[0] || 'en')
        this.label = settings.select_language_label || 'Select Language'
        this.enabled = this.options.length > 0
      } catch (error) {
        this.enabled = false
      }
    },

    languageLabel(language) {
      var api = this.translator()
      return api && typeof api.languageLabel === 'function'
        ? api.languageLabel(language)
        : language
    },

    changeLanguage() {
      var api = this.translator()
      if (api && typeof api.apply === 'function') {
        api.apply(this.language)
      }
    },

    toggleMenu() {
      this.setOpen(!this.open)
    },

    selectLanguage(language) {
      if (language !== this.language) {
        this.language = language
        this.changeLanguage()
      }
      this.setOpen(false)
    },

    close() {
      this.setOpen(false)
    },

    setOpen(open) {
      if (this.open === open) return
      this.open = open
      this.$emit('open-change', open)
    },

    onDocumentPointerDown(event) {
      if (!this.open) return
      if (this.$el && this.$el.contains(event.target)) return
      this.setOpen(false)
    },

    onDocumentKeyDown(event) {
      if (!this.open) return
      if (event.key === 'Escape') {
        this.setOpen(false)
      }
    },
  },
}
</script>

<style scoped>
.language-translator {
  position: relative;
  display: inline-flex;
  align-items: center;
  flex: 0 0 auto;
  min-width: 0;
}

.language-translator-select {
  box-sizing: border-box;
  width: 150px;
  min-width: 110px;
  max-width: 170px;
  height: 42px;

  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;

  color: var(--qb-text, #321247);
  background-color: var(--qb-surface, #ffffff);

  font: inherit;
  font-size: 12px;

  padding: 4px 30px 4px 10px;

  cursor: pointer;

  /* Global resets set `appearance: none` and strip the native arrow,
     so paint an explicit chevron instead. */
  -webkit-appearance: none;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.75 6 6.25 11 1.75' fill='none' stroke='%23321247' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 10px center;
  background-size: 12px 8px;
}

.language-translator-select:focus-visible {
  outline: 2px solid var(--qb-primary, #453d89);
  outline-offset: 1px;
}

html[data-theme="dark"] .language-translator-select {
  border-color: var(--qb-border, #2d2938);
  color: var(--qb-text, #f8f6fc);
  background-color: var(--qb-surface, #17151f);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.75 6 6.25 11 1.75' fill='none' stroke='%23f8f6fc' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
}

.language-translator-button {
  display: none;
  align-items: center;
  justify-content: center;
  gap: 5px;
  width: auto;
  min-width: 42px;
  height: 42px;
  padding: 0 10px;
  box-sizing: border-box;

  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;

  color: var(--qb-text, #321247);
  background: var(--qb-surface, #ffffff);

  cursor: pointer;
}

.language-translator-globe {
  width: 18px;
  height: 18px;
}

.language-translator-caret {
  width: 11px;
  height: 8px;
}

html[data-theme="dark"] .language-translator-button {
  border-color: var(--qb-border, #2d2938);
  color: var(--qb-text, #f8f6fc);
  background: var(--qb-surface, #17151f);
}

.language-translator-menu {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  z-index: 40;

  display: flex;
  flex-direction: column;
  min-width: 168px;
  width: min(220px, calc(100vw - 24px));
  max-width: calc(100vw - 24px);
  max-height: min(260px, 50vh);
  overflow-y: auto;

  padding: 6px;

  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;

  background: var(--qb-surface, #ffffff);
  box-shadow: 0 14px 34px rgba(31, 20, 63, 0.18);
}

html[data-theme="dark"] .language-translator-menu {
  border-color: var(--qb-border, #2d2938);
  background: var(--qb-surface, #17151f);
}

.language-translator-option {
  padding: 8px 10px;
  border: 0;
  border-radius: 8px;

  color: var(--qb-text, #321247);
  background: transparent;

  font: inherit;
  font-size: 13px;
  text-align: left;
  white-space: nowrap;

  cursor: pointer;
}

.language-translator-option:hover {
  background: var(--qb-border, #edf2f7);
}

.language-translator-option.is-active {
  color: #ffffff;
  background: var(--qb-primary, #453d89);
}

html[data-theme="dark"] .language-translator-option {
  color: var(--qb-text, #f8f6fc);
}

html[data-theme="dark"] .language-translator-option:hover {
  background: var(--qb-border, #2d2938);
}

@media (max-width: 760px) {
  .language-translator-select {
    display: none;
  }

  .language-translator-button {
    display: inline-flex;
  }
}
</style>
