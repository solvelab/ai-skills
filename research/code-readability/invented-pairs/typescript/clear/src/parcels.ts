export interface Parcel {
  code: string;
  phone: string;
  arrivedOn: Date;
}

export const DAYS_IN_LOCKER = 5;
export const DAY_MS = 24 * 60 * 60 * 1000;

export function daysLeftToCollect(parcel: Parcel, today: Date): number {
  const days = Math.floor((today.getTime() - parcel.arrivedOn.getTime()) / DAY_MS);
  return DAYS_IN_LOCKER - days;
}
