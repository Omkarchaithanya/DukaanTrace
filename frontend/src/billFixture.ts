export async function billFixture(smudged: boolean): Promise<File> {
  const name = smudged ? 'smudged_kirana_bill.png' : 'diwali_dryfruit_4l.png';
  const url = new URL(`./fixtures/${name}`, import.meta.url);
  const response = await fetch(url);
  if (!response.ok) throw new Error('Demo invoice image unavailable.');
  return new File([await response.blob()], name, { type: 'image/png' });
}

/** The fixed, checked-in unfamiliar invoice used for reproducible screenshots.
 *  Unlike the labelled samples above, this one is genuinely read by OCR. */
export async function heldOutInvoiceFixture(): Promise<File> {
  const name = 'held_out_invoice_demo.png';
  const url = new URL(`./fixtures/${name}`, import.meta.url);
  const response = await fetch(url);
  if (!response.ok) throw new Error('Held-out invoice fixture unavailable.');
  return new File([await response.blob()], name, { type: 'image/png' });
}
