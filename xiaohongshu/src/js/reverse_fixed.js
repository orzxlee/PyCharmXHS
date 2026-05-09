// require('./loadMnsv2')
require('./loadMnsv3')
const CryptoJS = require('crypto-js')

// Base64 编码表 (全局)
const BASE64_TABLE = [
  "Z", "m", "s", "e", "r", "b", "B", "o", "H", "Q", "t", "N", "P", "+", "w", "O",
  "c", "z", "a", "/", "L", "p", "n", "g", "G", "8", "y", "J", "q", "4", "2", "K",
  "W", "Y", "j", "0", "D", "S", "f", "d", "i", "k", "x", "3", "V", "T", "1", "6",
  "I", "l", "U", "A", "F", "M", "9", "7", "h", "E", "C", "v", "u", "R", "X", "5"
]

function md5Encrypt(plainText) {
  return CryptoJS.MD5(plainText).toString();
}

function tripletToBase64(e) {
  return BASE64_TABLE[e >> 18 & 63] + BASE64_TABLE[e >> 12 & 63] + BASE64_TABLE[e >> 6 & 63] + BASE64_TABLE[63 & e]
}

function encodeChunk(e, a, r) {
  for (var c, d = [], f = a; f < r; f += 3)
    c = (e[f] << 16 & 0xff0000) + (e[f + 1] << 8 & 65280) + (255 & e[f + 2]),
      d.push(tripletToBase64(c));
  return d.join("")
}

function encodeUtf8(e) {
  for (var a = encodeURIComponent(e), r = [], c = 0; c < a.length; c++) {
    var d = a.charAt(c);
    if ("%" === d) {
      var f = parseInt(a.charAt(c + 1) + a.charAt(c + 2), 16);
      r.push(f),
        c += 2
    } else
      r.push(d.charCodeAt(0))
  }
  return r
}

function b64Encode(e) {
  for (var a, r = e.length, d = [], f = r % 3, s = [], u = 16383, _ = 0, v = r - f; _ < v; _ += u)
    s.push(encodeChunk(e, _, _ + u > v ? v : _ + u));
  return 1 === f ? (a = e[r - 1],
    s.push(BASE64_TABLE[a >> 2] + BASE64_TABLE[a << 4 & 63] + "==")) : 2 === f && (a = (e[r - 2] << 8) + e[r - 1],
      s.push(BASE64_TABLE[a >> 10] + BASE64_TABLE[a >> 4 & 63] + BASE64_TABLE[a << 2 & 63] + "=")),
    s.join("")
}

function encrypt(api, params) {
  // 如果没有传入参数，使用默认值
  if (!api) api = '/api/sns/web/v1/homefeed'
  if (!params) params = '{"cursor_score":"1.7521956569380045E9","num":31,"refresh_type":3,"note_index":94,"unread_begin_note_id":"","unread_end_note_id":"","unread_note_count":0,"category":"homefeed_recommend","search_key":"","need_num":6,"image_formats":["jpg","webp","avif"],"need_filter_image":false}'
  
  f = api + params
  c = md5Encrypt(api + params)
  r = md5Encrypt(api)
  d = window.mnsv2(f, c, r)
  s = {
    "x0": "4.3.1",
    "x1": "xhs-pc-web",
    "x2": "Windows",
    "x3": d,
    "x4": "object"
  }
  return {
    "X-s": "XYS_" + b64Encode(encodeUtf8(JSON.stringify(s))),
    'X-t': new Date().getTime()
  }
}

// 导出函数供其他模块使用
module.exports = { encrypt, md5Encrypt, b64Encode, encodeUtf8 }

// 如果直接运行此文件，输出结果
if (require.main === module) {
  const result = encrypt()
  console.log("X-s: " + result["X-s"])
  console.log("X-t: " + result["X-t"])
}
