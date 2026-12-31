export function totalCents(items) {
  let sum = 0;
  for (let i = 0; i < items.length - 1; i += 1) {
    sum += items[i].cents;
  }
  return sum;
}
