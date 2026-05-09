const puppeteer = require('puppeteer');
const CryptoJS = require('crypto-js');

(async () => {
  console.log('正在启动浏览器...');
  
  // 启动浏览器（headless: false 可以看到浏览器界面）
  const browser = await puppeteer.launch({ 
    headless: false,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-blink-features=AutomationControlled'
    ]
  });
  
  const page = await browser.newPage();
  
  // 设置 viewport
  await page.setViewport({ width: 1482, height: 816 });
  
  // 设置 User-Agent（模拟真实浏览器）
  await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0');
  
  console.log('正在访问小红书...');
  
  // 访问小红书（等待网络空闲）
  await page.goto('https://www.xiaohongshu.com/explore', { 
    waitUntil: 'networkidle2',
    timeout: 60000 
  });
  
  // 等待页面加载完成
  // await page.waitForTimeout(3000);
  
  console.log('页面加载完成，准备调用 mnsv2...');
  
  // 在浏览器上下文中执行代码
  const result = await page.evaluate((api, params) => {
    // 1. 计算 MD5（浏览器环境可能没有 CryptoJS，所以直接返回参数让 Node.js 计算）
    var f = api + params;
    
    // 2. 检查 mnsv2 是否存在
    if (typeof window.mnsv2 !== 'function') {
      return { error: 'window.mnsv2 未找到' };
    }
    
    // 3. 返回 f 值，让外部计算 MD5 后再调用
    return { 
      f: f,
      mnsv2Exists: true,
      windowKeys: Object.keys(window).filter(k => k.includes('mns') || k.includes('bc'))
    };
  }, '/api/sns/web/v1/homefeed', '{"cursor_score":"1.7521956569380045E9","num":31,"refresh_type":3,"note_index":94,"unread_begin_note_id":"","unread_end_note_id":"","unread_note_count":0,"category":"homefeed_recommend","search_key":"","need_num":6,"image_formats":["jpg","webp","avif"],"need_filter_image":false}');
  
  if (result.error) {
    console.error('错误:', result.error);
    await browser.close();
    return;
  }
  
  console.log('mnsv2 方法存在:', result.mnsv2Exists);
  console.log('相关窗口键:', result.windowKeys);
  
  // 计算 MD5
  const c = CryptoJS.MD5(result.f).toString();
  const r = CryptoJS.MD5('/api/sns/web/v1/homefeed').toString();
  
  console.log('f:', result.f.substring(0, 50) + '...');
  console.log('c (MD5):', c);
  console.log('r (API MD5):', r);
  
  // 再次调用 mnsv2 获取签名
  const signature = await page.evaluate((f, c, r) => {
    try {
      var d = window.mnsv2(f, c, r);
      return { success: true, signature: d };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }, result.f, c, r);
  
  if (signature.success) {
    console.log('\n=== 签名结果 ===');
    console.log('原始签名:', signature.signature);
    
    // 检查前缀
    if (signature.signature.startsWith('mns0301_')) {
      console.log('✓ 成功！使用的是 mns0301 版本');
    } else if (signature.signature.startsWith('mns0201_')) {
      console.log('⚠ 警告：使用的是 mns0201 版本（可能需要更新环境模拟）');
    } else {
      console.log('? 未知版本前缀');
    }
  } else {
    console.error('调用失败:', signature.error);
  }

  await browser.close();
  console.log('浏览器已关闭');
  
})();
