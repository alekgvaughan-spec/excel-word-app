<template>
  <section class="panel">
    <h2>Excel imports</h2>
    <p class="lead">
      Augšupielādējiet eksportētu .xlsx failu. Katra derīga rinda tiek saglabāta kā ieraksts
      (Entry_ID no 3. kolonnas pēc pēdējā «/»).
    </p>
    <div class="row">
      <input type="file" accept=".xlsx,.xlsm" @change="onFile" />
    </div>
    <div class="row">
      <button :disabled="!file || loading" @click="upload">Apstrādāt un saglabāt</button>
    </div>
    <p v-if="loading" class="muted">Apstrādā…</p>
    <p v-if="message" class="ok">{{ message }}</p>
    <ul v-if="errors.length" class="err-list">
      <li v-for="(e, i) in errors" :key="i" class="err">{{ e }}</li>
    </ul>
  </section>
</template>

<script setup>
import { ref } from "vue";
import api from "../api.js";

const file = ref(null);
const loading = ref(false);
const message = ref("");
const errors = ref([]);

function onFile(ev) {
  const f = ev.target.files?.[0];
  file.value = f || null;
  message.value = "";
  errors.value = [];
}

async function upload() {
  if (!file.value) return;
  loading.value = true;
  message.value = "";
  errors.value = [];
  const fd = new FormData();
  fd.append("file", file.value);
  try {
    const { data } = await api.post("/upload", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    if (data.errors?.length) {
      errors.value = data.errors;
    } else {
      message.value = `Pievienoti: ${data.imported}, atjaunināti: ${data.updated}.`;
    }
  } catch (e) {
    errors.value = [e.response?.data?.detail || e.message || String(e)];
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
h2 {
  margin-top: 0;
}
.lead {
  color: var(--muted);
  line-height: 1.5;
}
.row {
  margin: 0.75rem 0;
}
.muted {
  color: var(--muted);
}
.err-list {
  margin: 0.5rem 0 0;
  padding-left: 1.2rem;
}
</style>
