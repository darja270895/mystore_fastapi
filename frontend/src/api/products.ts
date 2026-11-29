import {apiFetch} from './client';
import type {Product, ProductCreate} from '../types';

export function fetchProducts() {
    return apiFetch<Product[]>('/products/');
}

export function createProduct(body: ProductCreate) {
    return apiFetch<Product>('/products/', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}

export function deleteProduct(productId: number) {
    return apiFetch<Product>(`/products/${productId}`, {
        method: 'DELETE',
    });
}
