<template>
  <div ref="chartEl" class="apex-chart"></div>
</template>

<script>
import ApexCharts from 'apexcharts'

export default {
  name: 'ApexChart',

  props: {
    options: {
      type: Object,
      required: true,
    },
  },

  data() {
    return {
      chart: null,
      renderPromise: null,
    }
  },

  watch: {
    options: {
      deep: true,
      handler(options) {
        this.updateChart(options)
      },
    },
  },

  mounted() {
    this.renderChart()
  },

  beforeUnmount() {
    if (this.chart) {
      this.chart.destroy()
      this.chart = null
    }
  },

  methods: {
    clone(value) {
      if (typeof value === 'function' || value === null || typeof value !== 'object') {
        return value
      }

      if (Array.isArray(value)) {
        return value.map(item => this.clone(item))
      }

      const copy = {}

      Object.keys(value).forEach(key => {
        copy[key] = this.clone(value[key])
      })

      return copy
    },

    renderChart() {
      if (!this.$refs.chartEl) return

      this.chart = new ApexCharts(this.$refs.chartEl, this.clone(this.options))
      this.renderPromise = this.chart.render()
    },

    async updateChart(options) {
      if (!this.chart) return

      if (this.renderPromise) {
        await this.renderPromise
      }

      if (!this.chart) return

      await this.chart.updateOptions(this.clone(options), false, true)
    },
  },
}
</script>

<style scoped>
.apex-chart {
  width: 100%;
  min-width: 0;
  min-height: 350px;
}
</style>
