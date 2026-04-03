export function getSmartTags(analysis) {
  const tags = []

  const hasEarlyDrop = analysis?.drops?.some((d) => d.start <= 8)
  const hasLowMotion = analysis?.drops?.some((d) => d.reason.includes('low motion'))
  const hasRepetitive = analysis?.drops?.some((d) => d.reason.includes('repetitive'))

  if (hasEarlyDrop) tags.push('Hook Weak')
  if (hasLowMotion) tags.push('Too Slow')
  if (hasRepetitive) tags.push('Repetitive')

  if (!tags.length) tags.push('Momentum Strong')

  return tags
}

export function getDropAtTime(drops = [], t) {
  return drops.find((drop) => t >= drop.start && t <= drop.end)
}

export function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value))
}
