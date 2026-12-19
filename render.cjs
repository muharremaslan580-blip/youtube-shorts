// Zaman çizelgesini (timeline.json) kare kare çizip H.264 videoya dönüştürür.
// Kullanım: node render.cjs <timeline.json> <cikis_klasoru> [fps=30] [isci=3] [--stills=1.0,5.5]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const TEMPLATE = path.join(__dirname, 'assets', 'template.html');

async function openPage(browser, tl) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('[sayfa]', m.text()); });
  page.on('pageerror', e => console.error('[sayfa hatası]', e.message));
  await page.goto('file://' + TEMPLATE);
  await page.evaluate(t => window.init(t), tl);
  return page;
}

(async () => {
  const args = process.argv.slice(2);
  const stillsArg = args.find(a => a.startsWith('--stills='));
  const [tlPath, outDir, fpsStr, workersStr] = args.filter(a => !a.startsWith('--'));
  const tl = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
  const fps = Number(fpsStr || 30), W = Number(workersStr || 3);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-gpu', '--font-render-hinting=none'] });
  const t0 = Date.now();

  if (stillsArg) {
    const page = await openPage(browser, tl);
    for (const s of stillsArg.split('=')[1].split(',')) {
      const t = Number(s);
      await page.evaluate(x => window.renderAt(x), t);
      await page.screenshot({ path: path.join(outDir, `still_${t.toFixed(2)}.png`) });
    }
    await browser.close();
    console.log('stills ok');
    return;
  }

  const total = Math.round(tl.duration * fps), per = Math.ceil(total / W), segs = [];
  let doneFrames = 0;
  await Promise.all(Array.from({ length: W }, async (_, k) => {
    const a = k * per, b = Math.min(total, a + per);
    if (a >= b) return;
    const seg = path.join(outDir, `seg_${k}.mp4`); segs[k] = seg;
    const page = await openPage(browser, tl);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps), seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    const closed = new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg çıkış kodu ' + c)))));
    for (let i = a; i < b; i++) {
      await page.evaluate(x => window.renderAt(x), i / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 94 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      doneFrames++;
      if (k === 0 && (i - a) % 90 === 0) process.stderr.write(`  kare ${doneFrames}/${total} (${((Date.now() - t0) / 1000).toFixed(0)} sn)\n`);
    }
    ff.stdin.end(); await closed; await page.close();
  }));
  await browser.close();
  fs.writeFileSync(path.join(outDir, 'segs.txt'), segs.filter(Boolean).map(s => `file '${s}'`).join('\n') + '\n');
  console.log(`render tamam: ${total} kare, ${((Date.now() - t0) / 1000).toFixed(1)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
