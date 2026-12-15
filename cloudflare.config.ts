import { bindings, defineConfig, defineContainer, exports } from "cf/config";
import * as entrypoint from "./deploy/worker.ts" with { type: "cf-worker" };

const dashboard = defineContainer({
  name: "ml04-streamlit",
  schedulingPolicy: "durable-object",
  images: { base: { dockerfile: "./Dockerfile" } },
});

export default defineConfig({
  worker: {
    name: "ml04-streamlit-demo",
    entrypoint,
    compatibilityDate: "2026-12-15",
    env: {
      DASHBOARD: bindings.durableObject({
        worker: "ml04-streamlit-demo",
        exportName: "Dashboard",
      }),
    },
    exports: { Dashboard: exports.durableObject({ storage: "sqlite", container: dashboard }) },
  },
  containers: [dashboard],
});
