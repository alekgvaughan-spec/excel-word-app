<template>
  <section class="panel">
    <h2>Dokumenta ģenerēšana</h2>
    <p class="lead">
      Izvēlieties veidni un ierakstu (Entry_ID). Pēc lejupielādes jums tiks jautāts, vai dzēst
      ierakstu.
    </p>

    <div class="grid">
      <div>
        <label>Veidne (.docx)</label>
        <select v-model="templateName">
          <option disabled value="">— izvēlieties —</option>
          <option v-for="t in templates" :key="t.name" :value="t.name">{{ t.name }}</option>
        </select>
      </div>
      <div>
        <label>Entry_ID</label>
        <input v-model.number="entryId" type="number" min="1" placeholder="piem. 12345" />
      </div>
    </div>

    <div class="row">
      <button :disabled="!canGen || busy" @click="generate">Ģenerēt un lejupielādēt</button>
      <button class="secondary" :disabled="busy" @click="loadLists">Atjaunot sarakstus</button>
    </div>

    <p v-if="genErr" class="err">{{ genErr }}</p>
    <p v-if="lastFile" class="ok">
      Ģenerēts: {{ lastFile }}.
      <span v-if="promptDelete">Vai dzēst šo ierakstu pēc pārbaudes?</span>
    </p>

    <div v-if="promptDelete" class="prompt">
      <button @click="confirmDelete(true)">Jā, dzēst</button>
      <button class="secondary" @click="confirmDelete(false)">Nē, paturēt</button>
    </div>

    <h3>Ieraksti (nav dzēsti)</h3>
    <div class="table-wrap">
      <table v-if="entries.length">
        <thead>
          <tr>
            <th>Entry_ID</th>
            <th>Kategorija</th>
            <th>Objekts</th>
            <th>Statuss</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="e in entries" :key="e.id">
            <td>{{ e.entry_id }}</td>
            <td>{{ e.category }}</td>
            <td>{{ e.objekts }}</td>
            <td>{{ e.status }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else class="muted">Nav ierakstu.</p>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import api from "../api.js";

const templates = ref([]);
const entries = ref([]);
const templateName = ref("");
const entryId = ref(null);
const busy = ref(false);
const genErr = ref("");
const lastFile = ref("");
const lastEntryId = ref(null);
const promptDelete = ref(false);

const canGen = computed(() => templateName.value && entryId.value);

onMounted(loadLists);

async function loadLists() {
  genErr.value = "";
  try {
    const [t, e] = await Promise.all([api.get("/templates"), api.get("/entries")]);
    templates.value = t.data;
    entries.value = e.data;
  } catch (err) {
    genErr.value = err.response?.data?.detail || err.message;
  }
}

async function generate() {
  if (!canGen.value) return;
  busy.value = true;
  genErr.value = "";
  promptDelete.value = false;
  lastFile.value = "";
  try {
    const { data } = await api.post("/generate", {
      entry_id: entryId.value,
      template_name: templateName.value,
    });
    lastFile.value = data.file_name;
    lastEntryId.value = entryId.value;
    const url = data.download_path;
    const link = document.createElement("a");
    link.href = url;
    link.download = data.file_name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    promptDelete.value = true;
    await loadLists();
  } catch (e) {
    genErr.value = e.response?.data?.detail || e.message;
  } finally {
    busy.value = false;
  }
}

async function confirmDelete(yes) {
  if (lastEntryId.value == null) return;
  busy.value = true;
  try {
    await api.post("/entries/after-export", {
      entry_id: lastEntryId.value,
      delete_confirmed: yes,
    });
  } finally {
    busy.value = false;
    promptDelete.value = false;
    lastEntryId.value = null;
    await loadLists();
  }
}
</script>

<style scoped>
h2,
h3 {
  margin-top: 0;
}
.lead {
  color: var(--muted);
  line-height: 1.5;
}
.grid {
  display: grid;
  gap: 1rem;
  grid-template-columns: 1fr 1fr;
  margin-bottom: 0.75rem;
}
@media (max-width: 640px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
.row {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin: 0.75rem 0 1rem;
}
.prompt {
  display: flex;
  gap: 0.5rem;
  margin: 0.75rem 0;
}
.table-wrap {
  overflow: auto;
}
.muted {
  color: var(--muted);
}
</style>
