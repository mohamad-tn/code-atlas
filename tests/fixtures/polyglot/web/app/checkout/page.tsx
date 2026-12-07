'use client';
import { db } from '@prisma/client';
import { total } from '@/lib/cart';
export default function CheckoutPage() { return total([]); }
