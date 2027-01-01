import type { Visitor } from "./visitor.ts";

const FULL_PRICE = 40;

export function ticketPrice(visitor: Visitor): number {
  return FULL_PRICE - 15 * (Number(visitor.age < 12) + Number(visitor.age < 5));
}
