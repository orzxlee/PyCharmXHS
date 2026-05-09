// 修复：代理函数 - 正确监听指定变量名的对象
let setProxyArr = function (proxyObjArr) {
  for (let i = 0; i < proxyObjArr.length; i++) {
    const varName = proxyObjArr[i]; // 变量名（如 'window'/'document'）
    // 修复：handler 不再拼接对象，而是通过变量名动态获取
    const handler = `{
      get:function(target, property, receiver){
        // 特殊处理：对于 crypto 等具有严格 this 绑定的原生对象，直接返回原始值
        if (property === 'crypto' && target.crypto) {
          return target.crypto;
        }
        console.log("方法:","get","对象名:","${varName}","属性:",
        property,"属性类型:",typeof property,"属性值:",target[property],"属性值类型:",typeof target[property]);
        return Reflect.get(target, property, receiver);
      },
      set:function(target, property, value, receiver){
        console.log("方法:","set","对象名:","${varName}","属性:",
        property,"属性类型:",typeof property,"属性值:",value,"属性值类型:",typeof target[property]);
        return Reflect.set(target, property, value, receiver);
      }
    }`;
    // 修复：eval 中通过变量名操作，而非直接拼接对象
    eval(`try{
      // 先检查变量是否存在，不存在则初始化为空对象
      if (typeof ${varName} === 'undefined') {
        ${varName} = {};
      }
      ${varName} = new Proxy(${varName}, ${handler});
    } catch (e) {
      console.error("代理", "${varName}", "失败:", e);
      ${varName} = new Proxy({}, ${handler});
    }`);
  }
}

// 修复：watch 函数 - 启用 Proxy 监听
function watch(object) {
  const handler = {
    get: function (target, property, receiver) {
      // 排除无需监听的核心属性，避免日志刷屏
      if (!['isNaN', 'encodeURI', 'Uint8Array', 'undefined', 'JSON'].includes(property)) {
        console.log("方法:", "get", "对象", target, "属性:",
          property, "属性类型:", typeof property, "属性值:", target[property], "属性值类型:", typeof target[property]);
      }
      return Reflect.get(...arguments);
    },
    set: function (target, property, value, receiver) {
      console.log("方法:", "set", "对象:", target, "属性:",
        property, "属性类型:", typeof property, "属性值:", value, "属性值类型:", typeof target[property]);
      return Reflect.set(...arguments);
    }
  };
  // 修复：返回 Proxy 实例（原代码被注释）
  return new Proxy(object, handler);
}

// 模拟 Window 构造函数及 window 对象
function Window() {}
Window.prototype.constructor = Window;

// 确保 global 和 window 的引用一致性
if (typeof global !== 'undefined') {
    if (typeof window === 'undefined') {
        window = global;
    }
} else {
    window = {};
}

// 基础属性模拟
window.Buffer = typeof Buffer !== 'undefined' ? Buffer : {};
window.window = window.top = window.self = window.parent = window;
window.outerWidth = 1536;
window.outerHeight = 816;
window.innerWidth = 1482;
window.innerHeight = 246;
window.loadts = Date.now().toString();
window.xsecappid = 'xhs-pc-web';

// 修复 crypto 报错：使用 Node.js 的 webcrypto 或提供一个空实现
// Node.js 15+ 支持 globalThis.crypto
if (typeof globalThis.crypto !== 'undefined') {
    window.crypto = globalThis.crypto;
} else {
    // 简单的 polyfill，防止 crypto-js 或其他库报错
    window.crypto = {
        getRandomValues: function(arr) {
            for (let i = 0; i < arr.length; i++) {
                arr[i] = Math.floor(Math.random() * 256);
            }
            return arr;
        },
        subtle: {}
    };
}

window.chrome = watch({ runtime: {}, loadTimes: function() {}, csi: function() {} });

window.toString = function () { return '[object Window]'; };
window.watch = watch;
Object.setPrototypeOf(window, Window.prototype);

// 事件与核心 API 模拟
window.addEventListener = function () {};
window.removeEventListener = function () {};
window.dispatchEvent = function () {};
window.MouseEvent = function () {};
window.TouchEvent = function () {};
window.DeviceMotionEvent = function () {};
window.DeviceOrientationEvent = function () {};
window.requestAnimationFrame = function (cb) { return setTimeout(cb, 16); };
window.cancelAnimationFrame = function (id) { clearTimeout(id); };
window.requestIdleCallback = function () {};
window.XMLHttpRequest = function () {};
window.XMLHttpRequest.prototype.open = function () {};
window.XMLHttpRequest.prototype.send = function () {};
window.XMLHttpRequest.prototype.addEventListener = function () {};
window.XMLHttpRequest.prototype.setRequestHeader = function () {};

// 模拟 Element 及派生类 (完善原型链以通过 instanceof 检测)
function Element() {}
Element.prototype = Object.create(Object.prototype);
Element.prototype.constructor = Element;
Element.prototype.childNodes = [];
Element.prototype.getAttribute = function (arg) {
  if (['selenium', 'webdriver', 'driver'].includes(arg)) {
    return null; // 反爬：隐藏自动化测试标识
  }
  return '';
};
Element.prototype.removeChild = function (child) {
  return child;
};
Element.prototype.appendChild = function (child) {
  return child;
};

function HTMLElement() {
  Element.call(this);
}
HTMLElement.prototype = Object.create(Element.prototype);
HTMLElement.prototype.constructor = HTMLElement;
HTMLElement.prototype.style = {};
HTMLElement.prototype.classList = { add: function() {}, remove: function() {} };

function HTMLHtmlElement(tagName) {
  HTMLElement.call(this);
  this.tagName = tagName || 'HTML';
}
HTMLHtmlElement.prototype = Object.create(HTMLElement.prototype);
HTMLHtmlElement.prototype.constructor = HTMLHtmlElement;

function HTMLBodyElement() {
  HTMLElement.call(this);
  this.tagName = 'BODY';
}
HTMLBodyElement.prototype = Object.create(HTMLElement.prototype);
HTMLBodyElement.prototype.constructor = HTMLBodyElement;

function HTMLHeadElement() {
  HTMLElement.call(this);
  this.tagName = 'HEAD';
}
HTMLHeadElement.prototype = Object.create(HTMLElement.prototype);
HTMLHeadElement.prototype.constructor = HTMLHeadElement;

// 模拟 HTMLCollection
function HTMLCollection() {
  const tagNames = ['html', 'head', 'body'];
  this.length = tagNames.length;
  this.items = tagNames.map((tagName, index) => {
    let el;
    if (tagName === 'html') el = new HTMLHtmlElement('HTML');
    else if (tagName === 'body') el = new HTMLBodyElement();
    else el = new HTMLHeadElement();
    this[index] = el;
    return watch(el);
  });
}
HTMLCollection.prototype.item = function(index) { return this[index]; };
HTMLCollection.prototype[Symbol.iterator] = function () {
  let index = 0;
  const items = this.items;
  return {
    next: function () {
      if (index < items.length) {
        return { value: items[index++], done: false };
      } else {
        return { done: true };
      }
    }
  };
};

function HTMLAllCollection() {
  this.items = [];
  this.length = 1181;
}
HTMLAllCollection.prototype = Object.create(HTMLCollection.prototype);

// 模拟 Document 对象
function HTMLDocument() {
  this.cookie = 'abRequestId=38185039-44fb-5fd9-9112-89757ae0f8cc; a1=1983b9913508y00zb81f9ot8p8sx5asjqjas1gcvi50000170320; webId=7733c6b141ec3254623f16ae10f89ef5; gid=yjYqDjjySdAjyjYqDjjyqVkS28Yv88uDYyij0h3l9YUYMM28C20MVy888yW8qJ88Yyyjy4K4; xsecappid=xhs-pc-web; webBuild=5.14.0; websectiga=cf46039d1971c7b9a650d87269f31ac8fe3bf71d61ebf9d9a0a87efb414b816c; sec_poison_id=0db4194f-f877-4d3f-acf5-d5d538fa9650; loadts=1773027948230';
  this.documentElement = watch(new HTMLHtmlElement('HTML'));
  this.body = watch(new HTMLBodyElement());
  this.head = watch(new HTMLHeadElement());
  this.all = watch(new HTMLAllCollection());
  this.characterSet = 'UTF-8';
  this.charset = 'UTF-8';
  this.compatMode = 'CSS1Compat';
  this.documentURI = 'https://www.xiaohongshu.com/explore';
  this.domain = 'xiaohongshu.com';
  this.referrer = '';
  this.title = '';
  this.URL = 'https://www.xiaohongshu.com/explore?language=zh-CN';
}
HTMLDocument.prototype = Object.create(Element.prototype);
HTMLDocument.prototype.constructor = HTMLDocument;
HTMLDocument.prototype.addEventListener = function () {};
HTMLDocument.prototype.getElementsByTagName = function (arg) {
  return watch(new HTMLCollection());
};
HTMLDocument.prototype.getElementById = function (id) { return null; };
HTMLDocument.prototype.querySelector = function (selector) { return null; };
HTMLDocument.prototype.querySelectorAll = function (selector) { return []; };

document = new HTMLDocument();
window.Document = HTMLDocument;
window.HTMLDocument = HTMLDocument;
window.Element = Element;
window.HTMLElement = HTMLElement;
window.HTMLHtmlElement = HTMLHtmlElement;
window.HTMLBodyElement = HTMLBodyElement;

// 模拟 Navigator（浏览器信息）
function NavigatorUAData() {
  this.brands = [
    { brand: 'Not/A)Brand', version: '8' },
    { brand: 'Chromium', version: '138' },
    { brand: 'Microsoft Edge', version: '138' }
  ];
  this.platform = 'Windows';
  this.mobile = false;
}
function Navigator() {}
Navigator.prototype.userAgent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0';
Navigator.prototype.webdriver = false; // 反爬：隐藏 webdriver 标识
Navigator.prototype.language = 'zh-CN';
Navigator.prototype.languages = ['zh-CN', 'zh', 'en'];
Navigator.prototype.platform = 'Win32';
Navigator.prototype.appVersion = '5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0';
Navigator.prototype.appName = 'Netscape';
Navigator.prototype.appCodeName = 'Mozilla';
Navigator.prototype.product = 'Gecko';
Navigator.prototype.productSub = '20030107';
Navigator.prototype.vendor = 'Google Inc.';
Navigator.prototype.vendorSub = '';
Navigator.prototype.userAgentData = watch(new NavigatorUAData());
navigator = new Navigator();
window.Navigator = Navigator;
window.navigator = navigator;

// 模拟 Screen/History/Location
function Screen() {}
screen = new Screen();
window.Screen = Screen;

function History() {}
history = new History();
window.History = History;

function Location() {
  this.href = 'https://www.xiaohongshu.com/explore?language=zh-CN'; // 小红书页面地址
  this.protocol = 'https:';
  this.host = 'www.xiaohongshu.com';
  this.hostname = 'www.xiaohongshu.com';
  this.port = '';
  this.pathname = '/explore';
  this.search = '?language=zh-CN';
  this.hash = '';
  this.origin = 'https://www.xiaohongshu.com';
}
Location.prototype.toString = function() { return this.href; };
location = new Location();
window.Location = Location;
window.location = location;

// 修复：定义 localStorage 和 sessionStorage
const storageMock = {
  getItem: function (key) { return null; },
  setItem: function (key, value) {},
  removeItem: function (key) {},
  clear: function () {},
  length: 0,
  key: function(index) { return null; }
};
window.localStorage = watch(storageMock);
window.sessionStorage = watch(storageMock);

// 补充浏览器环境检测所需的缺失属性
// 1. Document 特有属性
document.documentMode = undefined; // IE 兼容模式标识
document.evaluate = undefined; // XPath 评估器

// 2. Window 特有属性与浏览器标识
window.safari = undefined; // Safari 浏览器标识
window.StyleMedia = undefined; // Edge/IE 样式媒体查询
window.opr = undefined; // Opera 浏览器标识
window.opera = undefined; // Opera 旧版标识
window.mozInnerScreenY = undefined; // Firefox 内部屏幕 Y 坐标

// 3. WebGL 相关构造函数
window.WebGLRenderingContext = function() {};
window.WebGL2RenderingContext = function() {};

// 4. 尝试触发 mns0301 版本的关键环境标记
// 很多加密脚本会通过检测某些新特性是否存在来决定是否启用新版签名
window.__SECURITY__VERSION__ = '3.0.1'; // 尝试注入版本标记
Object.defineProperty(window, 'isSecureContext', { value: true, writable: false });

// 5. 补充其他可能用于指纹检测的全局属性
// 模拟 window.insight (APM 监控对象)
window.insight = {
  sessionId: '4ee94e03-95ed-4fc1-832c-71732a290017',
  version: '1.3.12',
  queue: [],
  apmEmitterSample: {},
  sampleCache: {},
  isReady: true,
  isReportPluginBlock: false,
  options: { jsError: {}, http: {}, blankScreen: {}, debug: false },
  pageFluency: { startCustomScene: function(){}, endCustomScene: function(){} },
  perf: { mark: function(){}, markPoint: function(){}, measure: function(){}, sendEntriesByName: function(){} },
  performance: { useCustomTimingMetrics: function(){}, reportTimingMetrics: function(){} },
  getBaseDeviceInfo: function() { return {}; }
};

window._$ = undefined; // 常见的调试或框架残留标识
window.$_ = undefined;

// 对核心对象添加 Proxy 代理监听
// setProxyArr(['window', 'document', 'location', 'history', 'screen', 'navigator', 'localStorage']);

// 重写 RegExp 构造函数（可用于调试正则相关操作）
function RegExp() {
  debugger;
  return new window.RegExp(...arguments); // 兼容原生 RegExp
}
