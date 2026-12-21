// 카드뉴스 영상 장 렌더러: HTML 페이지의 window.seek(t)를 프레임마다 호출해 찍고 ffmpeg로 MP4를 만든다.
// 사용: node capture.js <page.html> <out.mp4> <초> [fps] [poster.png]
// 처음 한 번: 이 폴더에서 npm install (puppeteer-core만 받고 Chrome은 시스템 것을 쓴다)
// 페이지 규칙: window.seek(t)가 t초 시점의 화면을 결정적으로 그린다. 선택적으로 window.setup().
let puppeteer;
try { puppeteer = require('puppeteer-core'); } catch (e) {
  console.error('puppeteer-core가 없습니다. ' + __dirname + ' 에서 npm install 을 먼저 실행하세요.');
  process.exit(2);
}
const { spawn } = require('child_process');

const [, , page, out, secs, fpsArg, poster] = process.argv;
const fps = Number(fpsArg || 30);
const total = Math.round(Number(secs) * fps);
const chrome = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

(async () => {
  const browser = await puppeteer.launch({ executablePath: chrome, headless: true, userDataDir: require('fs').mkdtempSync(require('os').tmpdir() + '/cn-chrome-'),
    args: ['--hide-scrollbars', '--no-first-run', '--no-default-browser-check'], timeout: 90000 });
  const tab = await browser.newPage();
  await tab.setViewport({ width: 1080, height: 1350, deviceScaleFactor: 1 });
  await tab.goto('file://' + page, { waitUntil: 'networkidle0' });
  await tab.evaluate(() => document.fonts.ready);
  await tab.evaluate(() => (window.setup ? window.setup() : null));

  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-movflags', '+faststart', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });

  for (let i = 0; i < total; i++) {
    await tab.evaluate((t) => window.seek(t), i / fps);
    const buf = await tab.screenshot({ type: 'png' });
    if (i === 0 && poster) require('fs').writeFileSync(poster, buf);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('motion', out, total, 'frames');
})().catch((e) => { console.error(e); process.exit(1); });
