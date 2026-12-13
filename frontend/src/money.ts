export function parseRupees(text: string): number {
  const match = /^(\d+)(?:\.(\d{1,2}))?$/.exec(text.trim());
  if (!match) throw new Error('Enter rupees with up to two decimal places.');
  const amount =
    BigInt(match[1]) * 100n + BigInt((match[2] ?? '').padEnd(2, '0'));
  if (amount > BigInt(Number.MAX_SAFE_INTEGER))
    throw new Error('Amount is outside the supported range.');
  return Number(amount);
}
export function decimalRupees(paise: number): string {
  const p = BigInt(paise);
  return `${p / 100n}.${String(p % 100n).padStart(2, '0')}`;
}
export function barPercent(paise: number, maximum: number): number {
  return maximum > 0 ? Number((BigInt(paise) * 100n) / BigInt(maximum)) : 0;
}
