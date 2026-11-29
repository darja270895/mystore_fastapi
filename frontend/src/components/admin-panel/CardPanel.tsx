import {useCallback, useState} from 'react';
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query';
import {Badge, Button, Code, Group, NumberInput, Table, Text} from '@mantine/core';
import {
    IconPlus,
    IconRefresh,
    IconShoppingCart,
    IconTrash,
} from '@tabler/icons-react';
import {
    addToCard,
    checkoutCard,
    clearCard,
    fetchCard,
    removeFromCard,
} from '../../api/card';
import {queryKeys} from '../../api/queryKeys';
import {useEventSource} from '../../hooks/useEventSource';
import {LiveLog} from './LiveLog';
import {PanelSection} from './PanelSection';
import {StatusText} from './StatusText';

interface CardPanelProps {
    active: boolean;
}

export function CardPanel({active}: CardPanelProps) {
    const queryClient = useQueryClient();
    const [userId, setUserId] = useState<number | string>('');
    const [productId, setProductId] = useState<number | string>('');
    const [amount, setAmount] = useState<number | string>(1);
    const [status, setStatus] = useState('');
    const [isError, setIsError] = useState(false);

    const parsedUserId = typeof userId === 'number' ? userId : Number(userId);
    const hasUserId = Number.isFinite(parsedUserId) && parsedUserId > 0;

    const cardQuery = useQuery({
        queryKey: queryKeys.card(parsedUserId),
        queryFn: () => fetchCard(parsedUserId),
        enabled: hasUserId && active,
    });

    const refreshCard = useCallback(async () => {
        if (!hasUserId) return;
        await queryClient.invalidateQueries({queryKey: queryKeys.card(parsedUserId)});
    }, [hasUserId, parsedUserId, queryClient]);

    const live = useEventSource({
        path: '/card/events/live',
        enabled: active,
        eventNames: ['card'],
        onEvent: () => {
            void refreshCard();
        },
    });

    const requireUserId = () => {
        if (!hasUserId) {
            setIsError(true);
            setStatus('Enter a User ID first.');
            return false;
        }
        return true;
    };

    const addMutation = useMutation({
        mutationFn: addToCard,
        onSuccess: async (body) => {
            setIsError(false);
            setStatus(`Published event ${body.event_id} on ${body.channel} — subscriber updated Redis`);
            setProductId('');
            await refreshCard();
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const removeMutation = useMutation({
        mutationFn: removeFromCard,
        onSuccess: async () => {
            setIsError(false);
            setStatus('Remove event published — card updated');
            await refreshCard();
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const clearMutation = useMutation({
        mutationFn: clearCard,
        onSuccess: async () => {
            setIsError(false);
            setStatus('Clear event published — card emptied');
            await refreshCard();
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const checkoutMutation = useMutation({
        mutationFn: checkoutCard,
        onSuccess: async (purchases) => {
            setIsError(false);
            setStatus(`Checkout created ${purchases.length} purchase(s) via Purchases service`);
            await refreshCard();
            await queryClient.invalidateQueries({queryKey: queryKeys.purchases});
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const handleAdd = () => {
        if (!requireUserId()) return;
        const pid = Number(productId);
        if (!Number.isFinite(pid) || pid <= 0) {
            setIsError(true);
            setStatus('Please fill in User ID and Product ID.');
            return;
        }
        addMutation.mutate({
            user_id: parsedUserId,
            product_id: pid,
            amount: Number(amount) || 1,
        });
    };

    const items = cardQuery.data?.items ?? [];

    return (
        <PanelSection
            title="Card (Redis Pub/Sub)"
            description={
                <>
                    Add publishes to <Code>channel:card</Code>. A background subscriber writes the Redis HASH{' '}
                    <Code>card:user:{'{id}'}</Code>. Checkout calls the Purchases pipeline, then clears the Card.
                </>
            }
        >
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
                    onClick={handleAdd}
                    loading={addMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Add to Card
                </Button>
                <Button
                    leftSection={<IconRefresh size={16} />}
                    variant="light"
                    color="cyan"
                    onClick={() => {
                        if (!requireUserId()) return;
                        void cardQuery.refetch();
                    }}
                    loading={cardQuery.isFetching}
                    style={{flex: '0 0 auto'}}
                >
                    Refresh
                </Button>
                <Button
                    leftSection={<IconTrash size={16} />}
                    variant="light"
                    color="gray"
                    onClick={() => {
                        if (!requireUserId()) return;
                        clearMutation.mutate(parsedUserId);
                    }}
                    loading={clearMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Clear
                </Button>
                <Button
                    leftSection={<IconShoppingCart size={16} />}
                    variant="gradient"
                    gradient={{from: 'indigo', to: 'cyan'}}
                    onClick={() => {
                        if (!requireUserId()) return;
                        checkoutMutation.mutate(parsedUserId);
                    }}
                    loading={checkoutMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Buy Card → Purchases
                </Button>
            </Group>

            <StatusText
                message={
                    status
                    || (cardQuery.isError ? (cardQuery.error as Error).message : undefined)
                    || (cardQuery.isSuccess ? `Card has ${cardQuery.data.total_items} item(s)` : undefined)
                }
                error={isError || cardQuery.isError}
            />

            {!hasUserId ? (
                <Text size="sm" c="dimmed">Enter a User ID to load the card.</Text>
            ) : (
                <Table.ScrollContainer minWidth={480}>
                    <Table highlightOnHover withTableBorder>
                        <Table.Thead>
                            <Table.Tr>
                                <Table.Th>Product ID</Table.Th>
                                <Table.Th>Name</Table.Th>
                                <Table.Th>Amount</Table.Th>
                                <Table.Th />
                            </Table.Tr>
                        </Table.Thead>
                        <Table.Tbody>
                            {items.length === 0 ? (
                                <Table.Tr>
                                    <Table.Td colSpan={4}>Card is empty</Table.Td>
                                </Table.Tr>
                            ) : (
                                items.map((item) => (
                                    <Table.Tr key={item.product_id}>
                                        <Table.Td>
                                            <Badge color="teal" variant="light">{item.product_id}</Badge>
                                        </Table.Td>
                                        <Table.Td>{item.product_name ?? '—'}</Table.Td>
                                        <Table.Td>{item.amount}</Table.Td>
                                        <Table.Td>
                                            <Button
                                                size="xs"
                                                variant="light"
                                                color="red"
                                                loading={
                                                    removeMutation.isPending
                                                    && removeMutation.variables?.product_id === item.product_id
                                                }
                                                onClick={() =>
                                                    removeMutation.mutate({
                                                        user_id: parsedUserId,
                                                        product_id: item.product_id,
                                                    })
                                                }
                                            >
                                                Remove
                                            </Button>
                                        </Table.Td>
                                    </Table.Tr>
                                ))
                            )}
                        </Table.Tbody>
                    </Table>
                </Table.ScrollContainer>
            )}

            <LiveLog
                title="Live Card events (SSE ← Pub/Sub)"
                status={live.status}
                isError={live.isError}
                entries={live.log}
            />
        </PanelSection>
    );
}
