const express = require('express');
const xhsService = require('./xhsSignatureService');

// 加载环境变量（如果存在 .env 文件）
try {
  const fs = require('fs');
  const path = require('path');
  const envPath = path.join(__dirname, '.env');
  if (fs.existsSync(envPath)) {
    const envContent = fs.readFileSync(envPath, 'utf-8');
    envContent.split('\n').forEach(line => {
      const match = line.match(/^\s*([\w.]+)\s*=\s*(.*)?\s*$/);
      if (match) {
        process.env[match[1]] = match[2] || '';
      }
    });
    console.log('[配置] 已加载 .env 文件');
  }
} catch (e) {
  // 忽略错误
}

const app = express();
const PORT = 3001;

// 解析 JSON 请求体
app.use(express.json());

// CORS 支持
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Content-Type');
  next();
});

/**
 * 签名接口
 * POST /api/sign
 * Body: { api: string, params: string }
 */
app.post('/api/sign', async (req, res) => {
  try {
    const { api, params } = req.body;

    // 修改：允许 params 为空字符串（GET 请求的情况）
    if (!api || params === undefined || params === null) {
      return res.status(400).json({
        success: false,
        error: '缺少 api 参数或 params 为 null/undefined'
      });
    }

    console.log(`[签名请求] api: ${api}`);
    const startTime = Date.now();

    // 初始化服务（首次调用时自动初始化）
    await xhsService.init();

    // 生成完整的请求头
    const headers = await xhsService.generateHeaders(api, params);
    const endTime = Date.now();

    console.log(`[签名完成] 耗时: ${endTime - startTime}ms`);

    res.json({
      success: true,
      data: {
        'X-s': headers['X-s'],
        'X-t': headers['X-t']
      },
      time: endTime - startTime
    });

  } catch (error) {
    console.error('[签名错误]', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

/**
 * 健康检查接口
 * GET /api/health
 */
app.get('/api/health', (req, res) => {
  res.json({
    success: true,
    status: xhsService.isReady ? 'ready' : 'initializing'
  });
});

/**
 * 启动服务器
 */
async function startServer() {
  console.log('='.repeat(50));
  console.log('小红书签名服务启动中...');
  console.log('='.repeat(50));

  try {
    // 预先初始化浏览器
    await xhsService.init();
    
    app.listen(PORT, () => {
      console.log(`✅ 签名服务已启动: http://localhost:${PORT}`);
      console.log(`📝 签名接口: POST http://localhost:${PORT}/api/sign`);
      console.log(`💚 健康检查: GET http://localhost:${PORT}/api/health`);
      console.log('='.repeat(50));
    });
  } catch (error) {
    console.error('❌ 服务启动失败:', error);
    process.exit(1);
  }
}

// 优雅关闭
process.on('SIGTERM', async () => {
  console.log('\n正在关闭签名服务...');
  await xhsService.close();
  process.exit(0);
});

process.on('SIGINT', async () => {
  console.log('\n正在关闭签名服务...');
  await xhsService.close();
  process.exit(0);
});

startServer();
