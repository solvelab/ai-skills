import type { Parcel } from "./parcels.ts";

export function screenLine(parcel: Parcel): string {
  return `Parcel ${parcel.code}: type the code we sent to your phone.`;
}
