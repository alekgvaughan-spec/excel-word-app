import { createRouter, createWebHistory } from "vue-router";
import UploadView from "./views/UploadView.vue";
import ExportView from "./views/ExportView.vue";
import SettingsView from "./views/SettingsView.vue";
import StatsView from "./views/StatsView.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "upload", component: UploadView },
    { path: "/export", name: "export", component: ExportView },
    { path: "/settings", name: "settings", component: SettingsView },
    { path: "/stats", name: "stats", component: StatsView },
  ],
});
