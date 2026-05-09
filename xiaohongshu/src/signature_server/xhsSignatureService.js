const puppeteer = require('puppeteer');
const CryptoJS = require('crypto-js');

class XhsSignatureService {
  constructor() {
    this.browser = null;
    this.page = null;
    this.isReady = false;
  }

  /**
   * 初始化浏览器实例（只需调用一次）
   */
  async init() {
    if (this.isReady) return;

    console.log('[XHS签名服务] 正在启动浏览器...');
    
    // 配置浏览器启动选项
    const launchOptions = {
      headless: true, // 生产环境使用 headless 模式
      args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-blink-features=AutomationControlled',
        '--disable-gpu',
        '--disable-dev-shm-usage'
      ]
    };

    // 优先使用环境变量指定的 Chrome/Chromium 路径
    const executablePath = process.env.PUPPETEER_EXECUTABLE_PATH;
    if (executablePath) {
      console.log(`[XHS签名服务] 使用指定的浏览器路径: ${executablePath}`);
      launchOptions.executablePath = executablePath;
    }

    this.browser = await puppeteer.launch(launchOptions);

    this.page = await this.browser.newPage();
    
    // 设置浏览器特征
    await this.page.setViewport({ width: 1482, height: 816 });
    await this.page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0');

    console.log('[XHS签名服务] 正在访问小红书...');
    
    // 访问小红书并等待加载
    await this.page.goto('https://www.xiaohongshu.com/explore', {
      waitUntil: 'networkidle2',

      timeout: 60000
    });

    // 验证 mnsv2 是否可用
    const check = await this.page.evaluate(() => {
      return typeof window.mnsv2 === 'function';
    });

    if (!check) {
      throw new Error('window.mnsv2 未找到，页面可能未完全加载');
    }

    this.isReady = true;
    console.log('[XHS签名服务] 初始化完成，可以开始生成签名');
  }

  /**
   * 生成签名（快速调用）
   * @param {string} api - API 路径，如 '/api/sns/web/v1/homefeed'
   * @param {string} params - 请求参数 JSON 字符串
   * @returns {Promise<string>} 签名结果
   */
  async generateSignature(api, params) {
    if (!this.isReady) {
      await this.init();
    }

    const f = api + params;
    const c = CryptoJS.MD5(f).toString();
    const r = CryptoJS.MD5(api).toString();

    try {
      const signature = await this.page.evaluate((f, c, r) => {
        try {
          return window.mnsv2(f, c, r);
        } catch (e) {
          return { error: e.message };
        }
      }, f, c, r);

      if (typeof signature === 'object' && signature.error) {
        throw new Error(signature.error);
      }

      return signature;
    } catch (error) {
      console.error('[XHS签名服务] 签名生成失败:', error);
      throw error;
    }
  }

  /**
   * 生成完整的 X-s 和 X-t 请求头
   * @param {string} api - API 路径
   * @param {string} params - 请求参数 JSON 字符串
   * @returns {Promise<Object>} { 'X-s': string, 'X-t': number }
   */
  async generateHeaders(api, params) {
    const signature = await this.generateSignature(api, params);
    
    // Base64 编码函数（使用自定义字符表）
    const base64Chars = [
      "Z", "m", "s", "e", "r", "b", "B", "o", "H", "Q", "t", "N", "P", "+", "w", "O",
      "c", "z", "a", "/", "L", "p", "n", "g", "G", "8", "y", "J", "q", "4", "2", "K",
      "W", "Y", "j", "0", "D", "S", "f", "d", "i", "k", "x", "3", "V", "T", "1", "6",
      "I", "l", "U", "A", "F", "M", "9", "7", "h", "E", "C", "v", "u", "R", "X", "5"
    ];

    function tripletToBase64(e) {
      return base64Chars[e >> 18 & 63] + base64Chars[e >> 12 & 63] + base64Chars[e >> 6 & 63] + base64Chars[63 & e];
    }

    function encodeChunk(e, a, r) {
      let d = [];
      for (let f = a; f < r; f += 3) {
        let c = (e[f] << 16 & 0xff0000) + (e[f + 1] << 8 & 65280) + (255 & e[f + 2]);
        d.push(tripletToBase64(c));
      }
      return d.join("");
    }

    function encodeUtf8(e) {
      let a = encodeURIComponent(e);
      let r = [];
      for (let c = 0; c < a.length; c++) {
        let d = a.charAt(c);
        if ("%" === d) {
          let f = parseInt(a.charAt(c + 1) + a.charAt(c + 2), 16);
          r.push(f);
          c += 2;
        } else {
          r.push(d.charCodeAt(0));
        }
      }
      return r;
    }

    function b64Encode(e) {
      let a, r = e.length, d = r % 3, f = [];
      let s = 16383, u = 0, _ = r - d;
      for (; u < _; u += s) {
        f.push(encodeChunk(e, u, u + s > _ ? _ : u + s));
      }
      if (1 === d) {
        a = e[r - 1];
        f.push(base64Chars[a >> 2] + base64Chars[a << 4 & 63] + "==");
      } else if (2 === d) {
        a = (e[r - 2] << 8) + e[r - 1];
        f.push(base64Chars[a >> 10] + base64Chars[a >> 4 & 63] + base64Chars[a << 2 & 63] + "=");
      }
      return f.join("");
    }

    // 构造签名对象
    const signObj = {
      "x0": "4.3.5",
      "x1": "xhs-pc-web",
      "x2": "Windows",
      "x3": signature,
      "x4": ""
    };

    const x_s = "XYS_" + b64Encode(encodeUtf8(JSON.stringify(signObj)));
    const x_t = new Date().getTime();

    return {
      'X-s': x_s,
      'X-t': x_t
    };
  }

  /**
   * 关闭浏览器（程序退出时调用）
   */
  async close() {
    if (this.browser) {
      await this.browser.close();
      console.log('[XHS签名服务] 浏览器已关闭');
    }
  }
}

// 导出单例
module.exports = new XhsSignatureService();

// 如果直接运行此文件，执行测试
if (require.main === module) {
  (async () => {
    try {
      const xhsService = require('./xhsSignatureService');
      
      // 初始化
      await xhsService.init();

      // 测试生成签名
      const api = '/api/sns/web/v1/homefeed';
      const params = '{"cursor_score":"1.7521956569380045E9","num":31,"refresh_type":3}';

      console.log('\n=== 测试签名生成 ===');
      const startTime = Date.now();
      const headers = await xhsService.generateHeaders(api, params);
      const endTime = Date.now();

      console.log('X-s:', headers['X-s'].substring(0, 50) + '...');
      console.log('X-t:', headers['X-t']);
      console.log(`耗时: ${endTime - startTime}ms`);

      // 测试多次调用（验证复用效果）
      console.log('\n=== 批量测试（10次） ===');
      const batchStart = Date.now();
      for (let i = 0; i < 10; i++) {
        await xhsService.generateSignature(api, params);
      }
      const batchEnd = Date.now();
      console.log(`10次调用总耗时: ${batchEnd - batchStart}ms`);
      console.log(`平均每次: ${(batchEnd - batchStart) / 10}ms`);

      // 关闭浏览器
      await xhsService.close();
    } catch (error) {
      console.error('测试失败:', error);
      process.exit(1);
    }
  })();
}
