// 使用优化后的浏览器签名服务（复用浏览器实例，提升速度）
const xhsService = require('../xhsSignatureService');

async function encrypt(api, params) {
  // 初始化服务（首次调用时自动初始化）
  await xhsService.init();
  
  // 生成签名
  const signature = await xhsService.generateSignature(api, params);
  console.log("mns0301:" + signature);
  
  // 生成完整的请求头
  return await xhsService.generateHeaders(api, params);
}

// 测试代码
(async () => {
  try {
    const api = '/api/sns/web/v1/homefeed';
    const params = '{"cursor_score":"1.7521956569380045E9","num":31,"refresh_type":3,"note_index":94,"unread_begin_note_id":"","unread_end_note_id":"","unread_note_count":0,"category":"homefeed_recommend","search_key":"","need_num":6,"image_formats":["jpg","webp","avif"],"need_filter_image":false}';

    console.log("=== 开始生成签名 ===");
    const startTime = Date.now();
    
    const headers = await encrypt(api, params);
    
    const endTime = Date.now();
    console.log("\n=== 签名结果 ===");
    console.log("X-s:", headers['X-s']);
    console.log("X-t:", headers['X-t']);
    console.log(`\n总耗时: ${endTime - startTime}ms`);

    // 关闭浏览器
    await xhsService.close();
  } catch (error) {
    console.error('签名生成失败:', error);
    process.exit(1);
  }
})();

