import { addDays, format, isAfter } from "date-fns";

export function firstInvoiceDate(signedUpAt: Date): string {
  return format(addDays(signedUpAt, 30), "yyyy-MM-dd");
}

export function isTrialOver(signedUpAt: Date, now: Date): boolean {
  return isAfter(now, addDays(signedUpAt, 14));
}
