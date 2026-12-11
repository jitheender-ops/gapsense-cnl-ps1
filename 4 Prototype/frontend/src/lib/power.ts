// Two-proportion z-test sample size (pooled variance under H0), as used for the A/B design:
// 20% → 23% (15% relative) needs 2,943 per group; 5% relative needs 25,582.

/** Inverse standard normal CDF (Acklam's rational approximation, |error| < 1.2e-9). */
export function normInv(p: number): number {
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239]
  const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572]
  const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783]
  const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416]
  const lo = 0.02425
  if (p < lo) {
    const q = Math.sqrt(-2 * Math.log(p))
    return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
  }
  if (p > 1 - lo) return -normInv(1 - p)
  const q = p - 0.5
  const r = q * q
  return ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q) / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
}

/** Accounts per group to detect baseline → baseline × (1 + relLift). Two-sided alpha. */
export function sampleSizePerGroup(baseline: number, relLift: number, alpha = 0.05, power = 0.8): number {
  const p1 = baseline
  const p2 = baseline * (1 + relLift)
  const pBar = (p1 + p2) / 2
  const za = normInv(1 - alpha / 2)
  const zb = normInv(power)
  const num = za * Math.sqrt(2 * pBar * (1 - pBar)) + zb * Math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
  // Rounded to nearest, as the deck reports it (2,942.6 → 2,943; 25,582.2 → 25,582).
  return Math.round((num * num) / (p2 - p1) ** 2)
}

/** Smallest relative lift detectable with n per group (bisection on sampleSizePerGroup). */
export function minDetectableLift(n: number, baseline: number, alpha = 0.05, power = 0.8): number {
  let lo = 1e-4
  let hi = Math.min(10, 1 / baseline - 1 - 1e-9)
  if (sampleSizePerGroup(baseline, hi, alpha, power) > n) return Number.NaN
  for (let i = 0; i < 60; i++) {
    const mid = (lo + hi) / 2
    if (sampleSizePerGroup(baseline, mid, alpha, power) > n) lo = mid
    else hi = mid
  }
  return hi
}
