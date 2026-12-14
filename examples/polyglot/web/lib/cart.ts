import { format } from './format';
export const API_KEY_NAME = 'x';
export function total(items: number[]): number { return items.length; }
export const fmt = (n: number) => format(n);
