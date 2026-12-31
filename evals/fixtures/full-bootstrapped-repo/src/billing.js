export function calculatePlanTotal(seats, priceCents) {
  return Math.max(0, seats) * Math.max(0, priceCents);
}
