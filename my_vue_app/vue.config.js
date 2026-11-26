const { defineConfig } = require('@vue/cli-service')
const fs = require('fs'); // 确保引入 fs 模块
const path = require('path'); // 引入 path 模块

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 8080,
    // Production builds must not read local development credentials.
    https: process.env.NODE_ENV === 'production' ? false : {
      key: fs.readFileSync(path.resolve(__dirname, '../project_env/ssl/server.key')), // 私钥文件的路径
      cert: fs.readFileSync(path.resolve(__dirname, '../project_env/ssl/server.crt')), // 证书文件的路径
 
    },
    proxy: {
      '/api': {
        target: 'https://127.0.0.1:8080',
        secure: false,
        changeOrigin: true
      }
    }
  }
})
