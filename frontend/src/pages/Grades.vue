<template>
  <div class="app-shell">
    <main class="main-content">
      <div class="content-container">
        <!-- HEADER -->
        <section class="page-header">
          <PortalMenuButton />
          <div class="header-copy">
            <div class="title-row">
              <div class="title-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="22" height="22" fill="none">
                  <path d="M9 12.5 11 14.5 15.2 10" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M7 4h7l4 4v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
                  <path d="M14 4v4h4" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
                </svg>
              </div>
              <h1>My Grades</h1>
            </div>
            <p class="page-subtitle">Assessment results for your enrolled courses. Only your own records are shown.</p>
          </div>
        </section>

        <!-- ERROR -->
        <div v-if="error" class="error-box">
          <div class="error-icon">!</div>
          <div>
            <strong>Unable to load grades</strong>
            <p>{{ error }}</p>
            <button @click="load">Try Again</button>
          </div>
        </div>

        <!-- NO STUDENT RECORD -->
        <div v-else-if="!loading && !payload.studentName && payload.student === null" class="error-box">
          <div class="error-icon">!</div>
          <div>
            <strong>No student record</strong>
            <p>{{ payload.message || 'No student record is linked to this account yet. Contact your administrator.' }}</p>
          </div>
        </div>

        <template v-else>
          <!-- SUMMARY -->
          <section class="summary-grid">
            <article class="summary-card">
              <span class="summary-label">Assessments</span>
              <strong class="summary-value">{{ summary.total || results.length }}</strong>
              <span class="summary-hint">Graded results</span>
            </article>

            <article class="summary-card">
              <span class="summary-label">Average Score</span>
              <strong class="summary-value">{{ averagePercent }}<small v-if="averagePercent !== '—'" class="value-suffix">%</small></strong>
              <span class="summary-hint">Across all results</span>
            </article>

            <article class="summary-card">
              <span class="summary-label">Latest Grade</span>
              <strong class="summary-value">{{ summary.latestGrade || '—' }}</strong>
              <span class="summary-hint">Most recent result</span>
            </article>

            <article class="summary-card">
              <span class="summary-label">Subjects</span>
              <strong class="summary-value">{{ subjectCount }}</strong>
              <span class="summary-hint">{{ payload.standard || payload.academicYear || 'Enrolled courses' }}</span>
            </article>
          </section>

          <section class="overview-grid">
            <!-- PERFORMANCE OVERVIEW -->
            <article class="panel performance-panel">
              <div class="panel-header">
                <div>
                  <span class="eyebrow">PERFORMANCE</span>
                  <h2>Subject Overview</h2>
                  <p>Average score by subject from your results.</p>
                </div>
              </div>

              <div v-if="loading" class="loading-state">Loading grades…</div>
              <div v-else-if="!subjectPerformance.length" class="empty-state compact-empty">
                <strong>No performance data yet</strong>
                <p>Subject-wise performance will appear once results are published.</p>
              </div>
              <div v-else class="subject-list">
                <div v-for="subject in subjectPerformance" :key="subject.name" class="subject-row">
                  <div class="subject-top">
                    <div class="subject-name-wrap">
                      <span class="subject-dot"></span>
                      <span class="subject-name">{{ subject.name }}</span>
                    </div>
                    <div class="subject-score">
                      <strong>{{ subject.percent }}%</strong>
                      <span>{{ subject.grade || '—' }}</span>
                    </div>
                  </div>
                  <div class="progress-track" aria-hidden="true">
                    <div class="progress-fill" :class="gradeClass(subject.grade)" :style="{ width: subject.percent + '%' }"></div>
                  </div>
                  <div class="subject-meta">
                    <span>{{ subject.count }} {{ subject.count === 1 ? 'assessment' : 'assessments' }}</span>
                    <span>{{ subject.obtained }} / {{ subject.maximum }}</span>
                  </div>
                </div>
              </div>
            </article>

            <!-- GRADE SUMMARY -->
            <article class="panel snapshot-panel">
              <div class="panel-header">
                <div>
                  <span class="eyebrow">SUMMARY</span>
                  <h2>Grade Snapshot</h2>
                  <p>Quick view of your latest result.</p>
                </div>
              </div>

              <div class="snapshot-body">
                <div class="snapshot-highlight">
                  <span class="snapshot-label">Latest Assessment</span>
                  <strong class="snapshot-title">{{ latestResult ? (latestResult.assessment || latestResult.id) : 'No results yet' }}</strong>
                  <p class="snapshot-sub">
                    <span v-if="latestResult">{{ latestResult.subject || latestResult.course || 'Assessment result' }}</span>
                    <span v-else>Published results will appear here.</span>
                  </p>
                </div>

                <div class="snapshot-metrics">
                  <div class="snapshot-metric">
                    <span>Score</span>
                    <strong>{{ latestResult ? (latestResult.totalScore + ' / ' + latestResult.maximumScore) : '—' }}</strong>
                  </div>
                  <div class="snapshot-metric">
                    <span>Grade</span>
                    <strong>
                      <span v-if="latestResult && latestResult.grade" class="grade-chip" :class="gradeClass(latestResult.grade)">{{ latestResult.grade }}</span>
                      <span v-else>—</span>
                    </strong>
                  </div>
                  <div class="snapshot-metric">
                    <span>Student</span>
                    <strong>{{ payload.studentName || '—' }}</strong>
                  </div>
                  <div class="snapshot-metric">
                    <span>Standard</span>
                    <strong>{{ payload.standard || '—' }}</strong>
                  </div>
                </div>

                <div class="snapshot-note">
                  <span class="note-dot"></span>
                  <p>Select an assessment below to download its official result.</p>
                </div>
              </div>
            </article>
          </section>

          <!-- RESULTS -->
          <section class="panel">
            <div class="panel-header results-header">
              <div>
                <span class="eyebrow">ASSESSMENT RESULTS</span>
                <h2>Grade Book</h2>
                <p>Your submitted assessment results.</p>
              </div>

              <div class="grade-actions">
                <div class="assessment-dd-wrap">
                  <span class="assessment-dd-label">Assessment</span>
                  <div class="assessment-dd" v-bind:class="{ 'is-open': assessmentMenuOpen }">
                    <button
                      type="button"
                      class="assessment-dd-btn"
                      v-bind:aria-expanded="assessmentMenuOpen ? 'true' : 'false'"
                      v-on:click="toggleAssessmentMenu"
                      v-on:keydown.esc="closeAssessmentMenu"
                    >
                      <span class="assessment-dd-left">
                        <span class="assessment-dd-badge" aria-hidden="true">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M12 20h9"></path>
                            <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                          </svg>
                        </span>
                        <span class="assessment-dd-text">{{ selectedAssessmentLabel }}</span>
                      </span>
                      <svg
                        class="assessment-dd-arrow"
                        v-bind:class="{ 'is-rotated': assessmentMenuOpen }"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        aria-hidden="true"
                      >
                        <polyline points="6 9 12 15 18 9"></polyline>
                      </svg>
                    </button>
                    <div
                      class="assessment-dd-menu"
                      v-show="assessmentMenuOpen"
                      role="listbox"
                    >
                      <button
                        type="button"
                        class="assessment-dd-item"
                        v-bind:class="{ 'is-selected': selectedAssessment === '' }"
                        v-on:click="selectAssessment('')"
                      >
                        <span class="assessment-dd-item-dot" aria-hidden="true"></span>
                        <span class="assessment-dd-item-text">All Assessments</span>
                        <span class="assessment-dd-check" v-if="selectedAssessment === ''" aria-hidden="true">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="20 6 9 17 4 12"></polyline>
                          </svg>
                        </span>
                      </button>
                      <button
                        type="button"
                        class="assessment-dd-item"
                        v-for="item in assessments"
                        v-bind:key="item.value"
                        v-bind:class="{ 'is-selected': selectedAssessment === item.value }"
                        v-on:click="selectAssessment(item.value)"
                      >
                        <span class="assessment-dd-item-dot" aria-hidden="true"></span>
                        <span class="assessment-dd-item-text">{{ item.label }}</span>
                        <span class="assessment-dd-check" v-if="selectedAssessment === item.value" aria-hidden="true">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="20 6 9 17 4 12"></polyline>
                          </svg>
                        </span>
                      </button>
                    </div>
                  </div>
                </div>

                <button
                  class="download-button"
                  :disabled="!selectedAssessment || downloading"
                  @click="downloadResult"
                >
                  <span v-if="downloading">Generating…</span>
                  <span v-else>Download Result</span>
                </button>
              </div>
            </div>

            <p v-if="!selectedAssessment" class="download-hint">
              Select an assessment to download its result.
            </p>

            <p v-if="downloadError" class="download-error">
              {{ downloadError }}
            </p>

            <div v-if="loading" class="loading-state">Loading grades…</div>

            <div v-else-if="!filteredResults.length" class="empty-state">
              <strong v-if="!results.length">No grades yet</strong>
              <strong v-else>No submitted results for this assessment</strong>
              <p v-if="!results.length">Your assessment results will appear here once they are published.</p>
              <p v-else>Choose another assessment from the filter above.</p>
            </div>

            <div v-else class="table-wrap record-scroll">
              <table>
                <thead>
                  <tr>
                    <th>ASSESSMENT</th>
                    <th>SUBJECT</th>
                    <th>CRITERIA BREAKDOWN</th>
                    <th>SCORE</th>
                    <th>MAX</th>
                    <th>GRADE</th>
                  </tr>
                </thead>

                <tbody>
                  <tr v-for="row in filteredResults" :key="row.id">
                    <td>
                      <div class="assessment-cell">
                        <strong>{{ row.assessment || row.id }}</strong>
                        <span v-if="row.groupName || row.assessmentGroup">{{ row.groupName || row.assessmentGroup }}</span>
                      </div>
                    </td>
                    <td>{{ row.subject || row.course || '—' }}</td>
                    <td>
                      <div class="criteria-wrap">
                        <span
                          v-for="detail in row.details"
                          :key="detail.criteria"
                          class="criteria-chip"
                        >
                          {{ detail.criteria }}: {{ detail.score }}/{{ detail.maximumScore }}
                        </span>
                        <span v-if="!row.details || !row.details.length" class="muted-cell">—</span>
                      </div>
                    </td>
                    <td><strong class="score-value">{{ row.totalScore }}</strong></td>
                    <td>{{ row.maximumScore }}</td>
                    <td>
                      <span class="grade-chip" :class="gradeClass(row.grade)">
                        {{ row.grade || '—' }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </template>
      </div>
    </main>
  </div>
</template>

<script>
import PortalMenuButton from '@/components/PortalMenuButton.vue'

export default {
  name: 'Grades',

  components: {
    PortalMenuButton,
  },

  data() {
    return {
      loading: true,
      error: '',
      selectedAssessment: '',
      assessmentMenuOpen: false,
      downloading: false,
      downloadError: '',
      payload: {
        student: null,
        studentName: '',
        standard: '',
        program: '',
        academicYear: '',
        assessments: [],
        results: [],
        summary: {
          total: 0,
          latestScore: 0,
          latestGrade: '',
        },
      },
    }
  },

  computed: {
    results() {
      return Array.isArray(this.payload.results) ? this.payload.results : []
    },

    assessments() {
      return Array.isArray(this.payload.assessments) ? this.payload.assessments : []
    },

    selectedAssessmentLabel() {
      if (!this.selectedAssessment) {
        return 'All Assessments'
      }
      for (var i = 0; i < this.assessments.length; i++) {
        if (this.assessments[i].value === this.selectedAssessment) {
          return this.assessments[i].label
        }
      }
      return 'All Assessments'
    },

    filteredResults() {
      var list = []
      var parents = {}
      if (this.payload.assessmentGroupParents && typeof this.payload.assessmentGroupParents === 'object') {
        parents = this.payload.assessmentGroupParents
      }
      var allResults = this.results

      if (!this.selectedAssessment) {
        return allResults
      }

      var allowed = {}
      allowed[this.selectedAssessment] = true
      var changed = true
      var guard = 0
      while (changed && guard < 200) {
        changed = false
        guard++
        for (var key in allowed) {
          if (!allowed[key]) {
            continue
          }
          var p = parents[key]
          if (p && p !== 'All Assessment Groups' && !allowed[p]) {
            allowed[p] = true
            changed = true
          }
        }
        for (var i = 0; i < allResults.length; i++) {
          var g = allResults[i].assessmentGroup || ''
          if (g && allowed[g]) {
            var gp = parents[g]
            if (gp && gp !== 'All Assessment Groups' && !allowed[gp]) {
              allowed[gp] = true
              changed = true
            }
          }
        }
      }

      for (var i = 0; i < allResults.length; i++) {
        var row = allResults[i]
        var gname = row.assessmentGroup || ''
        if (allowed[gname]) {
          list.push(row)
        }
      }

      return list
    },

    summary() {
      return this.payload.summary || { total: 0, latestScore: 0, latestGrade: '' }
    },

    averagePercent() {
      var total = 0
      var max = 0
      for (var i = 0; i < this.results.length; i++) {
        total += Number(this.results[i].totalScore || 0)
        max += Number(this.results[i].maximumScore || 0)
      }
      if (!max) return '—'
      return Math.round((total / max) * 100)
    },

    subjectPerformance() {
      var map = {}
      for (var i = 0; i < this.results.length; i++) {
        var row = this.results[i]
        var name = row.subject || row.course || 'General'
        if (!map[name]) {
          map[name] = { name: name, obtained: 0, maximum: 0, count: 0, grade: '' }
        }
        map[name].obtained += Number(row.totalScore || 0)
        map[name].maximum += Number(row.maximumScore || 0)
        map[name].count += 1
        if (row.grade) map[name].grade = row.grade
      }
      var list = []
      for (var key in map) {
        var item = map[key]
        item.percent = item.maximum ? Math.round((item.obtained / item.maximum) * 100) : 0
        list.push(item)
      }
      list.sort(function(a, b) { return b.percent - a.percent })
      return list
    },

    subjectCount() {
      return this.subjectPerformance.length
    },

    latestResult() {
      return this.results.length ? this.results[0] : null
    },
  },

  mounted() {
    document.addEventListener('click', this.onDocumentClick)
    document.addEventListener('keydown', this.onDocumentKeydown)
    this.load()
  },
  beforeUnmount() {
    document.removeEventListener('click', this.onDocumentClick)
    document.removeEventListener('keydown', this.onDocumentKeydown)
  },

  methods: {
    onDocumentClick(e) {
      var root = this.$el
      if (!root) {
        return
      }
      if (!root.contains(e.target)) {
        this.assessmentMenuOpen = false
      }
    },
    onDocumentKeydown(e) {
      if (e.key === 'Escape') {
        this.assessmentMenuOpen = false
      }
    },
    toggleAssessmentMenu() {
      this.assessmentMenuOpen = !this.assessmentMenuOpen
    },
    closeAssessmentMenu() {
      this.assessmentMenuOpen = false
    },
    selectAssessment(val) {
      this.selectedAssessment = val
      this.assessmentMenuOpen = false
    },
    gradeClass(grade) {
      const value = String(grade || '').trim().toUpperCase()

      if (['A', 'A+', 'B', 'B+'].includes(value)) return 'grade-good'
      if (['C', 'C+', 'D'].includes(value)) return 'grade-mid'

      return 'grade-low'
    },

    downloadResult() {
      if (!this.selectedAssessment || this.downloading) {
        return
      }

      var self = this
      self.downloading = true
      self.downloadError = ''

      var url = '/api/method/frontend_custom_app.api.education.download_result?assessment_group=' + encodeURIComponent(self.selectedAssessment)

      fetch(url, {
        credentials: 'include',
        headers: { Accept: 'application/pdf' }
      }).then(function(response) {
        if (!response.ok) {
          return response.text().then(function(text) {
            var message = text || 'Unable to generate result.'
            var detail = message.match(/"exception":"([^"]+)"/)
            if (detail) {
              message = detail[1]
            }
            throw new Error(message)
          })
        }

        return response.blob().then(function(blob) {
          var disposition = response.headers.get('Content-Disposition') || ''
          var match = disposition.match(/filename="?([^";]+)"?/)
          var filename = match ? match[1] : 'Result.pdf'
          var objectUrl = window.URL.createObjectURL(blob)
          var link = document.createElement('a')

          link.href = objectUrl
          link.download = filename
          document.body.appendChild(link)
          link.click()
          document.body.removeChild(link)
          window.URL.revokeObjectURL(objectUrl)
        })
      }).then(function() {
        self.downloading = false
      }).catch(function(err) {
        self.downloading = false
        self.downloadError = err.message || 'Unable to generate result.'
      })
    },

    async load() {
      this.loading = true
      this.error = ''
      this.downloadError = ''

      try {
        const response = await fetch(
          '/api/method/frontend_custom_app.api.education.get_grades',
          { credentials: 'include', headers: { Accept: 'application/json' } }
        )

        const body = await response.json().catch(() => ({}))

        if (!response.ok) {
          const raw = body._server_messages

          if (raw) {
            try {
              const list = typeof raw === 'string' ? JSON.parse(raw) : raw
              throw new Error(JSON.parse(list[0])?.message || body.exception || '')
            } catch (parseError) {
              throw new Error(body.exception || `Server returned ${response.status}`)
            }
          }

          throw new Error(body.exception || `Server returned ${response.status}`)
        }

        this.payload = { ...this.payload, ...(body.message || {}) }

        var found = false
        for (var i = 0; i < this.assessments.length; i++) {
          if (this.assessments[i].value === this.selectedAssessment) {
            found = true
          }
        }

        if (this.selectedAssessment && !found) {
          this.selectedAssessment = ''
        }
      } catch (err) {
        console.error('Grades API error:', err)
        this.error = err.message || 'Unable to load grades.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  background: var(--qb-canvas, #f7f9fc);
}

.main-content {
  flex: 1;
  min-width: 0;
  margin-left: 255px;
  min-height: 100vh;
  overflow-y: auto;
  overflow-x: hidden;
}

.content-container {
  padding: 28px 28px 44px;
  max-width: 1500px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
  flex-wrap: wrap;
  gap: 12px 14px;
  margin-bottom: 22px;
}
.header-copy { flex: 1 1 180px; min-width: 0; }
.page-header > :deep(.portal-menu-button) { flex: 0 0 auto; }
@media (max-width: 1023px) {
  .page-header {
    display: grid !important;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: start;
    gap: 10px 12px;
  }
  .page-header > :deep(.portal-menu-button) {
    grid-column: 1;
    grid-row: 1;
    margin-top: 2px;
  }
  .page-header > .header-copy {
    grid-column: 2;
    grid-row: 1;
    min-width: 0;
  }
}

.title-row {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.title-icon {
  width: 46px;
  height: 46px;
  flex: 0 0 46px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-primary-text, #453d89);
}

.page-header h1 {
  margin: 0;
  color: var(--qb-text-strong, #251032);
  font-size: clamp(24px, 2vw, 30px);
  font-weight: 800;
  letter-spacing: -0.02em;
}

.page-header p,
.page-subtitle {
  margin: 8px 0 0;
  color: var(--qb-muted, #75657d);
  font-size: 13px;
}

.error-box {
  display: flex;
  gap: 14px;
  align-items: flex-start;
  padding: 18px 20px;
  border: 1px solid #fecaca;
  border-radius: 16px;
  background: var(--qb-surface, #fff);
  color: #991b1b;
  margin-bottom: 20px;
  box-shadow: 0 6px 20px rgba(69, 61, 137, 0.035);
}

.error-box button {
  margin-top: 10px;
  padding: 8px 14px;
  border: 0;
  border-radius: 8px;
  background: #dc2626;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.error-icon {
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: #fee2e2;
  font-weight: 800;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 16px;
}

.summary-card,
.panel {
  border: 1px solid var(--qb-border, #e7ddf0);
  border-radius: 16px;
  background: var(--qb-surface, #fff);
  box-shadow: 0 6px 20px rgba(69, 61, 137, 0.035);
}

.summary-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 18px 20px;
}

.summary-label {
  color: var(--qb-muted, #75657d);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.summary-value {
  color: var(--qb-text-strong, #251032);
  font-size: 27px;
  font-weight: 800;
  line-height: 1.1;
}

.value-suffix {
  margin-left: 2px;
  font-size: 15px;
  font-weight: 700;
  color: var(--qb-muted, #75657d);
}

.summary-hint {
  color: var(--qb-muted, #75657d);
  font-size: 12px;
}

.overview-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.panel {
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 20px 22px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
}

.grade-actions {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  flex-wrap: wrap;
}

.assessment-dd-wrap {
  display: flex;
  flex-direction: column;
  gap: 6px;
  position: relative;
}

.assessment-dd-label {
  font-size: 13px;
  color: var(--qb-text-soft, #475569);
}

.assessment-dd {
  position: relative;
  min-width: 280px;
}

.assessment-dd-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid var(--qb-border-strong, #cbd5e1);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
  color: var(--qb-text, #1E1B33);
  font-size: 13px;
  cursor: pointer;
  text-align: left;
}

.assessment-dd-btn:focus {
  outline: 2px solid var(--qb-primary, #453D89);
  outline-offset: 2px;
}

.assessment-dd-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.assessment-dd-badge {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--qb-surface-soft, #F1EEFA);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.assessment-dd-badge svg {
  width: 18px;
  height: 18px;
}

.assessment-dd-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assessment-dd-arrow {
  width: 18px;
  height: 18px;
  color: var(--qb-muted, #64748b);
  flex-shrink: 0;
  transition: transform 0.2s ease;
}

.assessment-dd-arrow.is-rotated {
  transform: rotate(180deg);
}

.assessment-dd-menu {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  right: 0;
  z-index: 50;
  background: var(--qb-surface, #fff);
  border: 1px solid var(--qb-border, #e2e8f0);
  border-radius: 12px;
  box-shadow: 0 10px 30px rgba(30, 27, 51, 0.12);
  max-height: 280px;
  overflow-y: auto;
  padding: 6px;
}

.assessment-dd-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 10px;
  border: none;
  background: transparent;
  border-radius: 8px;
  color: var(--qb-text, #1E1B33);
  font-size: 13px;
  cursor: pointer;
  text-align: left;
}

.assessment-dd-item:hover {
  background: var(--qb-surface-soft, #f3f0ff);
}

.assessment-dd-item.is-selected {
  background: var(--qb-surface-soft, #f8f5fa);
  font-weight: 600;
}

.assessment-dd-item-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--qb-primary, #453D89);
  flex-shrink: 0;
}

.assessment-dd-item-text {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assessment-dd-check {
  width: 18px;
  height: 18px;
  color: var(--qb-primary-text, #453D89);
  flex-shrink: 0;
}

.assessment-dd-check svg {
  width: 18px;
  height: 18px;
}

.download-button {
  padding: 10px 16px;
  border-radius: 10px;
  border: 1px solid #1E1B33;
  background: #1E1B33;
  color: #fff;
  font-weight: 700;
  cursor: pointer;
  align-self: flex-end;
}

.download-button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.download-hint {
  margin: 14px 22px 0;
  color: var(--qb-muted, #75657d);
  font-size: 12px;
}

.download-error {
  margin: 14px 22px 0;
  color: #b91c1c;
  font-size: 13px;
  font-weight: 600;
}

.eyebrow {
  display: block;
  margin-bottom: 6px;
  color: var(--qb-muted, #75657d);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.panel-header h2 {
  margin: 0;
  color: var(--qb-text-strong, #251032);
  font-size: 18px;
  font-weight: 800;
}

.panel-header p {
  margin: 6px 0 0;
  color: var(--qb-muted, #75657d);
  font-size: 13px;
}

.loading-state,
.empty-state {
  padding: 40px 22px;
  text-align: center;
  color: var(--qb-muted, #75657d);
  font-size: 13px;
}

.compact-empty {
  padding: 28px 22px;
}

.empty-state strong {
  display: block;
  margin-bottom: 6px;
  color: var(--qb-text-strong, #251032);
  font-size: 14px;
}

/* Subject performance */
.subject-list {
  padding: 16px 22px 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.subject-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.subject-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.subject-name-wrap {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.subject-dot {
  width: 8px;
  height: 8px;
  flex: 0 0 8px;
  border-radius: 50%;
  background: var(--qb-primary, #453d89);
}

.subject-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.subject-score {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 0 0 auto;
}

.subject-score strong {
  font-size: 13px;
  color: var(--qb-text-strong, #251032);
}

.subject-score span {
  font-size: 11px;
  font-weight: 700;
  color: var(--qb-muted, #75657d);
}

.progress-track {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: var(--qb-surface-soft, #f3eff9);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  min-width: 0;
  border-radius: 999px;
  background: var(--qb-primary, #453d89);
  transition: width 0.3s ease;
}

.progress-fill.grade-good { background: #22c55e; }
.progress-fill.grade-mid { background: #f59e0b; }
.progress-fill.grade-low { background: #ef4444; }

.subject-meta {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-size: 11px;
  color: var(--qb-muted, #75657d);
}

/* Snapshot */
.snapshot-body {
  padding: 18px 22px 22px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.snapshot-highlight {
  padding: 16px;
  border: 1px solid var(--qb-border-light, #f0eaf4);
  border-radius: 12px;
  background: var(--qb-surface-soft, #f8f5fa);
}

.snapshot-label {
  display: block;
  margin-bottom: 6px;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.snapshot-title {
  display: block;
  font-size: 16px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.snapshot-sub {
  margin: 6px 0 0;
  font-size: 12px;
  color: var(--qb-muted, #75657d);
}

.snapshot-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.snapshot-metric {
  padding: 12px 13px;
  border: 1px solid var(--qb-border-light, #f0eaf4);
  border-radius: 10px;
  background: var(--qb-surface, #fff);
}

.snapshot-metric span {
  display: block;
  margin-bottom: 4px;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--qb-muted, #75657d);
}

.snapshot-metric strong {
  font-size: 13px;
  font-weight: 800;
  color: var(--qb-text-strong, #251032);
  overflow-wrap: anywhere;
}

.snapshot-note {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  font-size: 12px;
  color: var(--qb-muted, #75657d);
}

.snapshot-note p { margin: 0; }

.note-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  margin-top: 5px;
  border-radius: 50%;
  background: var(--qb-primary, #453d89);
}

.table-wrap {
  overflow-x: auto;
}

.record-scroll {
  max-height: 360px;
  overflow-y: auto;
  scrollbar-width: thin;
  overscroll-behavior: auto;
}

.record-scroll thead th {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--qb-surface-soft, #f8f5fa);
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 860px;
}

th {
  padding: 12px 18px;
  text-align: left;
  color: var(--qb-muted, #75657d);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.07em;
  background: var(--qb-surface-soft, #f8f5fa);
  border-bottom: 1px solid var(--qb-border, #e7ddf0);
  white-space: nowrap;
}

td {
  padding: 14px 18px;
  color: var(--qb-text, #321247);
  font-size: 13px;
  border-bottom: 1px solid var(--qb-border-light, #f0eaf4);
  vertical-align: middle;
}

tbody tr:hover {
  background: var(--qb-surface-soft, #f8f5fa);
}

.assessment-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.assessment-cell strong {
  color: var(--qb-text-strong, #251032);
}

.assessment-cell span {
  font-size: 11px;
  color: var(--qb-muted, #75657d);
}

.criteria-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.criteria-chip {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 8px;
  background: var(--qb-surface-soft, #f8f5fa);
  color: var(--qb-text, #321247);
  font-size: 11px;
  font-weight: 600;
}

.muted-cell { color: var(--qb-muted, #75657d); }
.score-value { color: var(--qb-text-strong, #251032); }

.grade-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 34px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 800;
}

.grade-good {
  background: #dcfce7;
  color: #166534;
}

.grade-mid {
  background: #fef9c3;
  color: #854d0e;
}

.grade-low {
  background: #fee2e2;
  color: #991b1b;
}

@media (max-width: 1100px) {
  .overview-grid { grid-template-columns: 1fr; }
}

@media (max-width: 960px) {
  .main-content { margin-left: 0; }
  .content-container { padding: 16px 16px 36px; }
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .panel-header {
    flex-direction: column;
  }

  .grade-actions {
    width: 100%;
    flex-direction: column;
    align-items: stretch;
  }

  .assessment-dd {
    width: 100%;
    min-width: 0;
  }

  .download-button {
    width: 100%;
    align-self: stretch;
  }

  .record-scroll {
    max-height: 320px;
  }
}

@media (max-width: 560px) {
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .summary-card { padding: 14px; }
  .summary-value { font-size: 22px; }
  .snapshot-metrics { grid-template-columns: 1fr; }
}

</style>
