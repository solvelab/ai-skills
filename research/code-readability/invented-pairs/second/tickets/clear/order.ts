import { ticketPrice } from "./price.ts";
import type { Visitor } from "./visitor.ts";

export function orderTotal(visitors: Visitor[]): number {
  return visitors.reduce((total, visitor) => total + ticketPrice(visitor), 0);
}
