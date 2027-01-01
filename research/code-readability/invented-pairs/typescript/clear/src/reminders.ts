import { daysLeftToCollect, type Parcel } from "./parcels.ts";

export function parcelsToRemind(parcels: Parcel[], today: Date): Parcel[] {
  return parcels.filter((parcel) => daysLeftToCollect(parcel, today) === 1);
}
