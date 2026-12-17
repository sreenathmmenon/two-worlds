// Exact integer arithmetic, independent of the recorded model comparisons.
// Rates are stored as hundredths of a percent. Totals are optional as a pair.
function demonstrate(first, last, n, m, rounded) {
  const parseRate = text => {
    const re = rounded ? /^\d{1,3}(?:\.\d)?$/ : /^\d{1,3}(?:\.\d{1,2})?$/
    if (!re.test(text.trim()) || Number(text) > 100) {
      throw Error(rounded ? 'Use rates from 0 to 100 with at most one decimal place.' :
                            'Use rates from 0 to 100 with at most two decimal places.')
    }
    return Math.round(Number(text) * 100)
  }
  const a = parseRate(first), b = parseRate(last)
  const format = x => x.toLocaleString('en-US')
  if (n.trim() || m.trim()) {
    const size = text => {
      if (!/^[1-9]\d{0,8}$/.test(text.trim())) {
        throw Error('Enter both population totals as whole numbers from 1 to 999,999,999 without separators, or leave both blank.')
      }
      return Number(text)
    }
    const bounds = (rate, total) => {
      const lo = Math.max(0, Math.ceil((rate - (rounded ? 5 : 0)) * total / 10000))
      const hi = Math.min(total, Math.floor((rate + (rounded ? 5 : 0)) * total / 10000))
      if (lo > hi) throw Error('No whole count fits that rate and total. Check the precision and population.')
      return [lo, hi]
    }
    const [lo, hi] = bounds(a, size(n)), [nextLo, nextHi] = bounds(b, size(m))
    const range = (l, h) => l === h ? format(l) : format(l) + '–' + format(h)
    const verdict = nextLo > hi ? 'The count rose.' : nextHi < lo ? 'The count fell.' :
      lo === hi && hi === nextLo && nextLo === nextHi ? 'The count stayed the same.' :
      'The ranges overlap. Ask for the original counts.'
    return [verdict, 'Possible counts · ' + range(lo, hi) + ' → ' + range(nextLo, nextHi) + '.']
  }
  if (!rounded && (!a || !b)) {
    return [a === b ? 'Both counts were zero.' : !a ? 'The count rose.' : 'The count fell.',
            'An exact zero fixes the count at zero. A positive rate requires at least one person.']
  }
  // At one decimal, a small positive percentage can display as 0.0%.
  const x = a || 4, y = b || 4
  const up = Math.floor(x/y)+1, down = Math.floor(y/x)+1
  return ['Both outcomes fit. Ask for both population totals.',
          'Rise · '+format(x)+' of 10,000 → '+format(y*up)+' of '+format(10000*up),
          'Fall · '+format(x*down)+' of '+format(10000*down)+' → '+format(y)+' of 10,000',
          ...(!a || !b ? ['Here 0.04% displays as 0.0%.'] : [])]
}
