import {useState} from 'react';
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query';
import {
    Badge,
    Box,
    Button,
    Code,
    Group,
    List,
    NumberInput,
    Stack,
    Table,
    Text,
} from '@mantine/core';
import {IconPlus, IconRefresh} from '@tabler/icons-react';
import {
    createPurchase,
    fetchNotifications,
    fetchPurchases,
    fetchRecentPurchases,
    fetchStockMovements,
} from '../../api/purchases';
import {queryKeys} from '../../api/queryKeys';
import {useEventSource} from '../../hooks/useEventSource';
import {LiveLog} from './LiveLog';
import {PanelSection} from './PanelSection';
import {StatusText} from './StatusText';

interface PurchasesPanelProps {
    active: boolean;
}

function formatDate(value?: string) {
    if (!value) return '—';
    return new Date(value).toLocaleString();
}

export function PurchasesPanel({active}: PurchasesPanelProps) {
    const queryClient = useQueryClient();
    const [userId, setUserId] = useState<number | string>('');
    const [productId, setProductId] = useState<number | string>('');
    const [amount, setAmount] = useState<number | string>(1);
    const [notifUserId, setNotifUserId] = useState<number | string>('');
    const [status, setStatus] = useState('');
    const [isError, setIsError] = useState(false);
    const [recentEnabled, setRecentEnabled] = useState(false);
    const [movementsEnabled, setMovementsEnabled] = useState(false);
    const [notifEnabled, setNotifEnabled] = useState(false);

    const purchasesQuery = useQuery({
        queryKey: queryKeys.purchases,
        queryFn: fetchPurchases,
        enabled: active,
    });

    const recentQuery = useQuery({
        queryKey: queryKeys.recentPurchases,
        queryFn: fetchRecentPurchases,
        enabled: active && recentEnabled,
    });

    const movementsQuery = useQuery({
        queryKey: queryKeys.stockMovements,
        queryFn: fetchStockMovements,
        enabled: active && movementsEnabled,
    });

    const parsedNotifUserId =
        typeof notifUserId === 'number' ? notifUserId : Number(notifUserId);
    const hasNotifUser =
        Number.isFinite(parsedNotifUserId) && parsedNotifUserId > 0;

    const notificationsQuery = useQuery({
        queryKey: queryKeys.notifications(parsedNotifUserId),
        queryFn: () => fetchNotifications(parsedNotifUserId),
        enabled: active && notifEnabled && hasNotifUser,
    });

    const live = useEventSource({
        path: '/purchases/events/live',
        enabled: active,
        eventNames: ['purchase'],
        onEvent: () => {
            void queryClient.invalidateQueries({queryKey: queryKeys.purchases});
        },
    });

    const createMutation = useMutation({
        mutationFn: createPurchase,
        onSuccess: async (_data, variables) => {
            setIsError(false);
            setStatus('Purchase recorded!');
            setNotifUserId(variables.user_id);
            await queryClient.invalidateQueries({queryKey: queryKeys.purchases});
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const handleBuy = () => {
        const uid = Number(userId);
        const pid = Number(productId);
        if (!Number.isFinite(uid) || !Number.isFinite(pid) || uid <= 0 || pid <= 0) {
            setIsError(true);
            setStatus('Please fill in User ID and Product ID.');
            return;
        }
        createMutation.mutate({
            user_id: uid,
            product_id: pid,
            amount: Number(amount) || 1,
        });
    };

    const purchases = purchasesQuery.data ?? [];
    const recent = recentQuery.data ?? [];
    const movements = movementsQuery.data ?? [];
    const notifications = notificationsQuery.data ?? [];

    return (
        <PanelSection title="Purchases">
            <Group align="flex-end" grow preventGrowOverflow={false} wrap="wrap">
                <NumberInput
                    label="User ID"
                    placeholder="User ID"
                    value={userId}
                    onChange={setUserId}
                    min={1}
                />
                <NumberInput
                    label="Product ID"
                    placeholder="Product ID"
                    value={productId}
                    onChange={setProductId}
                    min={1}
                />
                <NumberInput
                    label="Amount"
                    placeholder="Amount"
                    value={amount}
                    onChange={setAmount}
                    min={1}
                />
                <Button
                    leftSection={<IconPlus size={16} />}
                    variant="gradient"
                    gradient={{from: 'teal', to: 'cyan', deg: 90}}
                    onClick={handleBuy}
                    loading={createMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Buy
                </Button>
                <Button
                    leftSection={<IconRefresh size={16} />}
                    variant="light"
                    color="cyan"
                    onClick={() => purchasesQuery.refetch()}
                    loading={purchasesQuery.isFetching}
                    style={{flex: '0 0 auto'}}
                >
                    Refresh
                </Button>
            </Group>

            <StatusText
                message={
                    status
                    || (purchasesQuery.isError ? (purchasesQuery.error as Error).message : undefined)
                    || (purchasesQuery.isSuccess ? `Loaded ${purchases.length} purchases` : undefined)
                }
                error={isError || purchasesQuery.isError}
            />

            <Table.ScrollContainer minWidth={560}>
                <Table highlightOnHover withTableBorder>
                    <Table.Thead>
                        <Table.Tr>
                            <Table.Th>ID</Table.Th>
                            <Table.Th>User ID</Table.Th>
                            <Table.Th>Product ID</Table.Th>
                            <Table.Th>Amount</Table.Th>
                            <Table.Th>Date</Table.Th>
                        </Table.Tr>
                    </Table.Thead>
                    <Table.Tbody>
                        {purchases.length === 0 ? (
                            <Table.Tr>
                                <Table.Td colSpan={5}>No purchases yet</Table.Td>
                            </Table.Tr>
                        ) : (
                            purchases.map((purchase) => (
                                <Table.Tr key={purchase.id}>
                                    <Table.Td>
                                        <Badge color="teal" variant="light">{purchase.id}</Badge>
                                    </Table.Td>
                                    <Table.Td>{purchase.user_id}</Table.Td>
                                    <Table.Td>{purchase.product_id}</Table.Td>
                                    <Table.Td>{purchase.amount}</Table.Td>
                                    <Table.Td>{formatDate(purchase.created_at)}</Table.Td>
                                </Table.Tr>
                            ))
                        )}
                    </Table.Tbody>
                </Table>
            </Table.ScrollContainer>

            <Stack gap="xs" mt="xl" pt="md" style={{borderTop: '1px solid rgba(200, 220, 230, 0.12)'}}>
                <Text fw={600} c="gray.1">Recent (Redis)</Text>
                <Group>
                    <Button
                        variant="light"
                        color="cyan"
                        onClick={() => {
                            setRecentEnabled(true);
                            void queryClient.invalidateQueries({queryKey: queryKeys.recentPurchases});
                        }}
                        loading={recentQuery.isFetching}
                    >
                        Load recent
                    </Button>
                </Group>
                <StatusText
                    message={
                        recentQuery.isError
                            ? (recentQuery.error as Error).message
                            : recentQuery.isSuccess
                                ? `Loaded ${recent.length} recent items`
                                : undefined
                    }
                    error={recentQuery.isError}
                />
                <List spacing="sm" size="sm" c="gray.3">
                    {recent.length === 0 && recentQuery.isSuccess ? (
                        <List.Item>No recent purchases in Redis</List.Item>
                    ) : (
                        recent.map((item) => (
                            <List.Item key={`${item.purchase_id}-${item.product_id}`}>
                                purchase #{item.purchase_id} — user {item.user_id} — {item.product_name} x
                                {item.amount} — {item.total_price}
                            </List.Item>
                        ))
                    )}
                </List>
            </Stack>

            <Stack gap="xs" mt="xl" pt="md" style={{borderTop: '1px solid rgba(200, 220, 230, 0.12)'}}>
                <Text fw={600} c="gray.1">Stock movements</Text>
                <Group>
                    <Button
                        variant="light"
                        color="cyan"
                        onClick={() => {
                            setMovementsEnabled(true);
                            void queryClient.invalidateQueries({queryKey: queryKeys.stockMovements});
                        }}
                        loading={movementsQuery.isFetching}
                    >
                        Load movements
                    </Button>
                </Group>
                <StatusText
                    message={
                        movementsQuery.isError
                            ? (movementsQuery.error as Error).message
                            : movementsQuery.isSuccess
                                ? `Loaded ${movements.length} movements`
                                : undefined
                    }
                    error={movementsQuery.isError}
                />
                <Table.ScrollContainer minWidth={640}>
                    <Table highlightOnHover withTableBorder>
                        <Table.Thead>
                            <Table.Tr>
                                <Table.Th>ID</Table.Th>
                                <Table.Th>Product</Table.Th>
                                <Table.Th>Delta</Table.Th>
                                <Table.Th>Reason</Table.Th>
                                <Table.Th>Purchase</Table.Th>
                                <Table.Th>Date</Table.Th>
                            </Table.Tr>
                        </Table.Thead>
                        <Table.Tbody>
                            {movements.length === 0 ? (
                                <Table.Tr>
                                    <Table.Td colSpan={6}>No stock movements yet</Table.Td>
                                </Table.Tr>
                            ) : (
                                movements.map((m) => (
                                    <Table.Tr key={m.id}>
                                        <Table.Td>
                                            <Badge color="teal" variant="light">{m.id}</Badge>
                                        </Table.Td>
                                        <Table.Td>{m.product_id}</Table.Td>
                                        <Table.Td>{m.delta}</Table.Td>
                                        <Table.Td>{m.reason}</Table.Td>
                                        <Table.Td>{m.purchase_id ?? '—'}</Table.Td>
                                        <Table.Td>{formatDate(m.created_at)}</Table.Td>
                                    </Table.Tr>
                                ))
                            )}
                        </Table.Tbody>
                    </Table>
                </Table.ScrollContainer>
            </Stack>

            <Stack gap="xs" mt="xl" pt="md" style={{borderTop: '1px solid rgba(200, 220, 230, 0.12)'}}>
                <Text fw={600} c="gray.1">Notifications</Text>
                <Group align="flex-end" wrap="wrap">
                    <NumberInput
                        label="User ID"
                        placeholder="User ID"
                        value={notifUserId}
                        onChange={setNotifUserId}
                        min={1}
                    />
                    <Button
                        variant="light"
                        color="cyan"
                        onClick={() => {
                            const uid = Number(notifUserId) || Number(userId);
                            if (!uid) {
                                setIsError(true);
                                setStatus('Enter a User ID first.');
                                return;
                            }
                            setNotifUserId(uid);
                            setNotifEnabled(true);
                            void queryClient.invalidateQueries({
                                queryKey: queryKeys.notifications(uid),
                            });
                        }}
                        loading={notificationsQuery.isFetching}
                    >
                        Load notifications
                    </Button>
                </Group>
                <StatusText
                    message={
                        notificationsQuery.isError
                            ? (notificationsQuery.error as Error).message
                            : notificationsQuery.isSuccess
                                ? `Loaded ${notifications.length} notifications`
                                : undefined
                    }
                    error={notificationsQuery.isError}
                />
                <Stack gap="sm">
                    {notifications.length === 0 && notificationsQuery.isSuccess ? (
                        <Text size="sm" c="dimmed">No notifications for this user</Text>
                    ) : (
                        notifications.map((n) => (
                            <Box
                                key={n.id}
                                p="sm"
                                style={{
                                    borderRadius: 10,
                                    background: 'rgba(17, 35, 47, 0.55)',
                                    textAlign: 'left',
                                }}
                            >
                                <Text size="sm" c="gray.2">
                                    #{n.id} [{n.kind}] {n.is_read ? 'read' : 'unread'} — {formatDate(n.created_at)}
                                </Text>
                                <Code block mt="xs" style={{whiteSpace: 'pre-wrap', wordBreak: 'break-word'}}>
                                    {n.payload}
                                </Code>
                            </Box>
                        ))
                    )}
                </Stack>
            </Stack>

            <LiveLog
                title="Live events (SSE)"
                status={live.status}
                isError={live.isError}
                entries={live.log}
            />
        </PanelSection>
    );
}
