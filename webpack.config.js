export default defineConfig({
  server: {
    proxy: {
      '/local-images': {
        target: 'file:///C:/Users/Вероника/Pictures',
        rewrite: (path) => path.replace(/^\/local-images/, ''),
        changeOrigin: true
      }
    }
  }
})