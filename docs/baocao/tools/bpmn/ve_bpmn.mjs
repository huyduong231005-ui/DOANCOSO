// Vẽ ảnh PNG từ file .bpmn bằng bpmn-js trong Edge headless.
// node ve_bpmn.mjs <a.bpmn> <a.png> [<b.bpmn> <b.png> ...]
import { createRequire } from 'module'
import { readFileSync } from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const require = createRequire(import.meta.url)
// ponytail: dùng playwright có sẵn của gstack và Edge của máy, không cài trình duyệt riêng
const { chromium } = require('C:/Users/ACER/.claude/skills/gstack/node_modules/playwright')
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'

const args = process.argv.slice(2)
const browser = await chromium.launch({ executablePath: EDGE })
const page = await browser.newPage({ deviceScaleFactor: 3, viewport: { width: 2400, height: 1400 } })
await page.setContent('<html><body style="margin:0;background:#fff"><div id="c" style="width:2400px;height:1400px"></div><div id="out"></div></body></html>')
await page.addScriptTag({ path: path.join(HERE, 'node_modules/bpmn-js/dist/bpmn-viewer.production.min.js') })

for (let i = 0; i < args.length; i += 2) {
  const xml = readFileSync(args[i], 'utf8')
  await page.evaluate(async (xml) => {
    const font = 'Times New Roman'
    const v = new window.BpmnJS({
      container: '#c',
      textRenderer: {
        defaultStyle: { fontFamily: font, fontSize: 15, lineHeight: 1.15 },
        externalStyle: { fontFamily: font, fontSize: 14, lineHeight: 1.15 }
      }
    })
    await v.importXML(xml)
    const { svg } = await v.saveSVG()
    v.destroy()
    document.getElementById('out').innerHTML = svg
    // Chữ đen (bpmn-js tô chữ theo màu viền); nhãn làn và pool cùng font.
    for (const t of document.querySelectorAll('#out text')) { t.style.fontFamily = font; t.style.fill = '#000' }
  }, xml)
  await page.locator('#out svg').screenshot({ path: args[i + 1] })
  console.log('ok', args[i + 1])
}
await browser.close()
