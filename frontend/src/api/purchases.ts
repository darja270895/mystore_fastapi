import {apiFetch} from './client';
import type {
    Notification,
    Purchase,
    PurchaseCreate,
    RecentPurchase,
    StockMovement,
} from '../types';

export function fetchPurchases() {
    return apiFetch<Purchase[]>('/purchases/');
}

export function createPurchase(body: PurchaseCreate) {
    return apiFetch<Purchase>('/purchases/', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}

export function fetchRecentPurchases() {
    return apiFetch<RecentPurchase[]>('/purchases/recent');
}

export function fetchStockMovements() {
    return apiFetch<StockMovement[]>('/purchases/stock-movements');
}

export function fetchNotifications(userId: number) {
    return apiFetch<Notification[]>(`/purchases/notifications/${userId}`);
}
