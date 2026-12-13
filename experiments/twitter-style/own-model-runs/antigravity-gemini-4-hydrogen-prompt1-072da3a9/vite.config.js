import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

export default defineConfig({
  plugins: [viteSingleFile()],
  assetsInclude: ["**/*.vert", "**/*.frag", "**/*.glsl"],
  build: {
    target: "es2020",
    assetsInlineLimit: 100 * 1024 * 1024,
    cssCodeSplit: false,
    outDir: "dist",
    emptyOutDir: true
  }
});
