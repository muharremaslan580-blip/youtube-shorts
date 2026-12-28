// Yazı katmanını saydam PNG karelerine çizer.
// node yazi.cjs <veri.json> <klasör> [işçi=2] [--kare=0,40]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const args = process.argv.slice(2), ek = args.find(a => a.startsWith('--kare='));
  const [veri, klasor, isci] = args.filter(a => !a.startsWith('--'));
  const d = JSON.parse(fs.readFileSync(veri, 'utf8')), W = Number(isci || 2);
  fs.mkdirSync(klasor, { recursive: true });
  const kareler = ek ? ek.slice(7).split(',').map(Number) : Array.from({ length: d.kare }, (_, i) => i);
  const br = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-gpu', '--font-render-hinting=none'] });
  await Promise.all(Array.from({ length: W }, async (_, w) => {
    const p = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    p.on('pageerror', e => { console.error('[sayfa]', e.message); process.exitCode = 1; });
    await p.goto('file://' + path.join(__dirname, 'yazi.html'));
    await p.evaluate(x => window.init(x), d);
    for (let j = w; j < kareler.length; j += W) {
      await p.evaluate(t => window.renderAt(t), kareler[j] / d.fps);
      await p.screenshot({ path: path.join(klasor, String(kareler[j]).padStart(4, '0') + '.png'), omitBackground: true });
    }
  }));
  await br.close();
  console.log(`yazı tamam: ${kareler.length} kare`);
})().catch(e => { console.error(e); process.exit(1); });
