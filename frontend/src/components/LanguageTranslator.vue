<template>
  <select
    v-if="enabled"
    v-model="language"
    class="language-translator-select"
    :aria-label="label"
    :title="label"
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
</template>

<script>
export default {
  name: 'LanguageTranslator',

  data() {
    return {
      enabled: false,
      options: [],
      language: 'en',
      label: 'Select Language',
      onLanguageChange: null,
    }
  },

  mounted() {
    var self = this

    this.onLanguageChange = function(event) {
      if (event.detail && event.detail.language) {
        self.language = event.detail.language
      }
    }

    var target = window.top || window
    target.addEventListener('backend-dashboard-language-change', this.onLanguageChange)

    this.loadLanguages()
  },

  beforeUnmount() {
    var target = window.top || window
    if (this.onLanguageChange) {
      target.removeEventListener('backend-dashboard-language-change', this.onLanguageChange)
    }
  },

  methods: {
    translator() {
      var target = window.top || window
      return target.backendDashboardLanguageTranslator || window.backendDashboardLanguageTranslator || null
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
  },
}
</script>
