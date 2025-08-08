import tailwind from "@astrojs/tailwind";
import { defineConfig } from "astro/config";

export default defineConfig({
  integrations: [tailwind({ applyBaseStyles: true })],
  server: {
    port: 4321,
    host: true,
  },
  devToolbar: { enabled: false },
  vite: {
    server: {
      proxy: {
        "/generate": { target: "http://127.0.0.1:8000", changeOrigin: true },
        "/publish": { target: "http://127.0.0.1:8000", changeOrigin: true },
      },
    },
  },
});
