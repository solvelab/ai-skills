import type { Visitor } from "./visitor.ts";

const FULL_PRICE = 40;
const CHILD_PRICE = 25; // from 5 to 11 years old
const SMALL_CHILD_PRICE = 10; // under 5

export function ticketPrice(visitor: Visitor): number {
  if (visitor.age < 5) return SMALL_CHILD_PRICE;
  if (visitor.age < 12) return CHILD_PRICE;
  return FULL_PRICE;
}
