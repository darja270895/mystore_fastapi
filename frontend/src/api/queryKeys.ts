export const queryKeys = {
    users: ['users'] as const,
    products: ['products'] as const,
    card: (userId: number) => ['card', userId] as const,
    purchases: ['purchases'] as const,
    recentPurchases: ['purchases', 'recent'] as const,
    stockMovements: ['purchases', 'stock-movements'] as const,
    notifications: (userId: number) => ['purchases', 'notifications', userId] as const,
};
