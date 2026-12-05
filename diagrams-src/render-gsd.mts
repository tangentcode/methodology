// Renders a .gsd diagram to a standalone SVG with the platform's own gs-sketch element.
// Run it through render-gsd.sh; it needs a platform checkout (see README.md in this folder).
import { it } from 'vitest'
import '/gs/components/GsSketch'
import '/gs/components/GsDefs.mjs'
import '/gs/shapes/GsNodeShape'
import '/gs/shapes/GsEdgeShape'
import '/gs/shapes/GsTextShape'
import '/gs/shapes/GsRectShape'
import '/gs/shapes/GsEllipseShape'
import '/gs/shapes/GsGroup'
import { readFileSync, writeFileSync } from 'node:fs'

const frame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 50)))

it('renders the .gsd to SVG', async () => {
  // happy-dom cannot load the gamesketchlib module, and the components are imported above.
  document.body.innerHTML = readFileSync(process.env.GSD_IN!, 'utf8').replace(/<script[^>]*><\/script>/g, '')
  await frame(); await frame()
  const sketch: any = document.querySelector('gs-sketch')
  // The sketch has no SVG export yet, so take its svg element and add the namespace.
  const svg: string = sketch._svg.outerHTML.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ')
  writeFileSync(process.env.SVG_OUT!, svg + '\n')
})
