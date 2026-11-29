import {apiFetch} from './client';
import type {User, UserCreate} from '../types';

export function fetchUsers() {
    return apiFetch<User[]>('/users/');
}

export function createUser(body: UserCreate) {
    return apiFetch<User>('/users/', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}
