<template>
  <section class="panel">
    <h2>Statistika</h2>
    <button class="secondary" :disabled="loading" @click="load">Atjaunot</button>
    <p v-if="loading" class="muted">Ielādē…</p>
    <p v-if="err" class="err">{{ err }}</p>

    <div v-if="data" class="blocks">
      <div>
        <h3>Imports</h3>
        <p>Kopā ieraksti: <strong>{{ data.import_stats.total_records }}</strong></p>
        <table>
          <thead>
            <tr>
              <th>Kategorija</th>
              <th>Skaits</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(n, k) in data.import_stats.by_category" :key="k">
              <td>{{ k }}</td>
              <td>{{ n }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div>
        <h3>Eksports</h3>
        <p>
          Ģenerētie dokumenti (žurnāls): <strong>{{ data.export_stats.total_exports }}</strong>
        </p>
        <p>
          Ieraksti ar statusu «exported»: <strong>{{ data.exported_records_count }}</strong>
        </p>
        <table>
          <thead>
            <tr>
              <th>Kategorija</th>
              <th>Skaits</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(n, k) in data.export_stats.by_category" :key="k">
              <td>{{ k }}</td>
              <td>{{ n }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="chartData" class="chart-box">
      <h3>Dokumenti pa kategorijām un nedēļām (piektdiena–ceturtdiena)</h3>
      <Bar :data="chartData" :options="chartOptions" />
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { Bar } from "vue-chartjs";
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale,
} from "chart.js";
import api from "../api.js";

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale);

const loading = ref(false);
const err = ref("");
const data = ref(null);

const chartData = computed(() => {
  const rows = data.value?.exports_per_week;
  if (!rows?.length) return null;
  const weeks = [...new Set(rows.map((r) => r.week))].sort();
  const cats = [...new Set(rows.map((r) => r.category))];
  const datasets = cats.map((cat, i) => {
    const palette = ["#3d8bfd", "#a371f7", "#3fb950", "#f0883e", "#f85149"];
    const col = palette[i % palette.length];
    return {
      label: cat,
      backgroundColor: col,
      data: weeks.map((w) => {
        const row = rows.find((r) => r.week === w && r.category === cat);
        return row ? row.count : 0;
      }),
    };
  });
  return { labels: weeks, datasets };
});

const chartOptions = {
  responsive: true,
  plugins: {
    legend: { position: "bottom", labels: { color: "#8b9cb3" } },
  },
  scales: {
    x: {
      ticks: { color: "#8b9cb3", maxRotation: 45, minRotation: 45 },
      grid: { color: "#2a3647" },
    },
    y: {
      beginAtZero: true,
      ticks: { color: "#8b9cb3" },
      grid: { color: "#2a3647" },
    },
  },
};

onMounted(load);

async function load() {
  loading.value = true;
  err.value = "";
  try {
    const res = await api.get("/stats");
    data.value = res.data;
  } catch (e) {
    err.value = e.response?.data?.detail || e.message;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
h2,
h3 {
  margin-top: 0;
}
.blocks {
  display: grid;
  gap: 1.5rem;
  grid-template-columns: 1fr 1fr;
  margin-top: 1rem;
}
@media (max-width: 720px) {
  .blocks {
    grid-template-columns: 1fr;
  }
}
.chart-box {
  margin-top: 1.5rem;
  max-width: 100%;
}
.muted {
  color: var(--muted);
}
</style>
