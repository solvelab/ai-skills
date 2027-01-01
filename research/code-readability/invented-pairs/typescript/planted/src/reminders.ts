import { daysWaiting, type Parcel } from "./parcels.ts";

export function parcelsToRemind(parcels: Parcel[], today: Date): Parcel[] {
  return parcels.filter((parcel) => daysWaiting(parcel, today) === 1);
}
