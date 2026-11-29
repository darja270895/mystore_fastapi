import {apiFetch} from './client';
import type {Card, CardAdd, CardPublishResponse, CardRemove, Purchase} from '../types';

export function fetchCard(userId: number) {
    return apiFetch<Card>(`/card/${userId}`);
}

export function addToCard(body: CardAdd) {
    return apiFetch<CardPublishResponse>('/card/add', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}

export function removeFromCard(body: CardRemove) {
    return apiFetch<CardPublishResponse>('/card/remove', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}

export function clearCard(userId: number) {
    return apiFetch<CardPublishResponse>(`/card/clear/${userId}`, {
        method: 'POST',
    });
}

export function checkoutCard(userId: number) {
    return apiFetch<Purchase[]>(`/card/checkout/${userId}`, {
        method: 'POST',
    });
}
