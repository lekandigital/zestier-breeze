// Procedural reflections, highlights and water droplets in design coordinates.
export function drawOrnaments(canvas) {
  const context = canvas.getContext('2d')

  function glow(x, y, radiusX, radiusY, strength, tint = '240, 251, 255', angle = 0) {
    context.save()
    context.translate(x, y)
    context.rotate(angle)
    context.scale(radiusX, radiusY)
    const haze = context.createRadialGradient(0, 0, 0, 0, 0, 1)
    haze.addColorStop(0, `rgba(${tint}, ${strength})`)
    haze.addColorStop(0.20, `rgba(${tint}, ${strength * 0.62})`)
    haze.addColorStop(0.54, `rgba(${tint}, ${strength * 0.18})`)
    haze.addColorStop(1, `rgba(${tint}, 0)`)
    context.fillStyle = haze
    context.fillRect(-1, -1, 2, 2)
    context.restore()
  }

  function star(x, y, radius, strength, angle = 0, stretch = 1) {
    const tint = '245, 246, 255'
    glow(x, y, radius * 0.54, radius * 0.51, strength * 0.58, tint)
    glow(x, y, radius, Math.max(1.25, radius * 0.10), strength * 0.84, tint, angle)
    glow(x, y, radius * stretch, Math.max(0.95, radius * 0.07), strength * 0.68, tint, angle + Math.PI / 2)
    glow(x, y, radius * 0.24, radius * 0.20, strength * 0.92, tint)
    glow(x, y, Math.max(radius * 0.11, 1), Math.max(radius * 0.095, 1), strength, '255, 255, 255')
  }

  function bubble(x, y, radius, strength = 1, hue = 'blue') {
    const blue = hue === 'blue'
    context.save()
    context.translate(x, y)
    context.scale(radius, radius)
    context.globalAlpha = strength
    context.beginPath()
    context.arc(0, 0, 0.985, 0, Math.PI * 2)
    context.clip()
    const edge = context.createRadialGradient(0.04, 0.08, 0.35, 0, 0, 1)
    edge.addColorStop(0, blue ? '#14aff404' : '#bbeeba06')
    edge.addColorStop(0.56, blue ? '#45c7fa32' : '#caeab837')
    edge.addColorStop(0.78, blue ? '#17638d34' : '#244b2944')
    edge.addColorStop(0.92, blue ? '#013b7586' : '#20382c70')
    edge.addColorStop(1, blue ? '#a8f6ffb0' : '#d8ffddb5')
    context.fillStyle = edge
    context.fillRect(-1, -1, 2, 2)
    glow(-0.19, 0.78, 0.87, 0.30, 0.72, blue ? '193, 251, 255' : '221, 252, 209', 0.18)
    glow(0.14, -0.73, 0.43, 0.24, 0.93, '232, 251, 255', 0.24)
    glow(-0.26, -0.58, 0.52, 0.37, 0.76, '205, 245, 255', -0.31)
    glow(0.39, -0.51, 0.21, 0.25, 0.90, '255, 255, 255', -0.39)
    glow(-0.72, -0.23, 0.15, 0.48, 0.45, '174, 231, 255', 0.21)
    glow(0.48, 0.57, 0.28, 0.34, 0.30, '172, 246, 250')
    context.restore()
  }

  // Wide, faint reflections beyond the edge of the glass.
  const arc = context.createLinearGradient(1425, 110, 1535, 151)
  arc.addColorStop(0, 'rgba(156, 211, 243, 0)')
  arc.addColorStop(0.62, 'rgba(159, 212, 239, 0.16)')
  arc.addColorStop(1, 'rgba(174, 216, 239, 0.25)')
  context.fillStyle = arc
  context.beginPath()
  context.moveTo(1417, 186)
  context.quadraticCurveTo(1507, 159, 1548, 111)
  context.lineTo(1554, 60)
  context.quadraticCurveTo(1519, 129, 1417, 186)
  context.fill()

  const leftArc = context.createLinearGradient(0, 490, 42, 531)
  leftArc.addColorStop(0, 'rgba(181, 221, 245, 0.18)')
  leftArc.addColorStop(1, 'rgba(153, 211, 242, 0)')
  context.fillStyle = leftArc
  context.beginPath()
  context.moveTo(-6, 465)
  context.quadraticCurveTo(12, 533, 38, 562)
  context.quadraticCurveTo(13, 549, -6, 501)
  context.fill()

  for (const [x, y, radius, strength] of [
    [300, 704, 23, 0.10], [1440, 975, 29, 0.10], [1298, 1026, 38, 0.11],
  ]) {
    context.beginPath()
    context.arc(x, y, radius, 0, Math.PI * 2)
    context.fillStyle = `rgba(224, 250, 232, ${strength})`
    context.fill()
  }

  for (const [x, y, radius, strength, hue] of [
    [19, 29, 7, 0.77], [323, 604, 8, 0.73], [279, 640, 15, 0.94],
    [142, 849, 13, 0.75, 'green'], [237, 864, 12, 0.74, 'green'],
    [1511, 217, 10, 0.93], [1510, 369, 17, 1], [1499, 449, 4, 0.40],
    [1514, 865, 15, 0.91, 'green'], [1429, 140, 6, 0.30], [1448, 165, 8, 0.34],
  ]) bubble(x, y, radius, strength, hue)

  glow(931, 49, 51, 12, 0.49, '231, 246, 255', -1.22)
  glow(1459, 29, 53, 29, 0.55, '219, 224, 255', 0.12)
  glow(1480, 50, 60, 9, 0.37, '242, 237, 248', 1.15)
  glow(109, 950, 75, 22, 0.12, '215, 245, 218', 0.23)
  glow(381, 752, 14, 91, 0.19, '223, 250, 216', 0.08)
  glow(23, 1010, 39, 6, 0.45, '210, 240, 236', 0.56)

  for (const [x, y, radius, strength, angle, stretch] of [
    [352, 44, 15, 0.89, -0.48], [449, 25, 16, 0.91, 0.02, 0.49],
    [674, 25, 10, 0.41, 0.06, 0.55], [937, 29, 38, 1, 0.33, 1.18],
    [1004, 24, 10, 0.37, 0.01], [1083, 25, 15, 0.89, 0.04, 0.65],
    [1471, 30, 58, 1, 0.79, 0.76], [1519, 36, 4, 0.63, 0.25],
    [1499, 282, 5, 0.63, 0.24], [1499, 323, 4, 0.39, 0.3],
    [326, 490, 9, 0.84, -0.22], [213, 735, 11, 0.88, 0.32],
    [139, 814, 19, 0.98, 0.46], [352, 896, 16, 0.96, -0.46],
    [299, 982, 21, 0.91, 0.44], [21, 1009, 12, 0.58, 0.56],
    [396, 847, 13, 0.57, 0.76], [442, 953, 9, 0.66, 0.05],
    [842, 986, 23, 0.92, -0.45], [959, 858, 11, 0.72, 0.24],
    [1191, 847, 10, 0.60, 0.01], [1127, 972, 10, 0.59, 0.6],
    [51, 881, 8, 0.63, 0.4], [1040, 958, 7, 0.63, 0.6],
  ]) star(x, y, radius, strength, angle, stretch)
}
