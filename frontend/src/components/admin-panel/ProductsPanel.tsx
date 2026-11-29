import {useState} from 'react';
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query';
import {ActionIcon, Badge, Button, Group, NumberInput, Table, TextInput} from '@mantine/core';
import {IconPlus, IconRefresh, IconTrash} from '@tabler/icons-react';
import {createProduct, deleteProduct, fetchProducts} from '../../api/products';
import {queryKeys} from '../../api/queryKeys';
import {PanelSection} from './PanelSection';
import {StatusText} from './StatusText';

export function ProductsPanel() {
    const queryClient = useQueryClient();
    const [name, setName] = useState('');
    const [stock, setStock] = useState<number | string>('');
    const [price, setPrice] = useState<number | string>('');
    const [status, setStatus] = useState('');
    const [isError, setIsError] = useState(false);

    const productsQuery = useQuery({
        queryKey: queryKeys.products,
        queryFn: fetchProducts,
    });

    const createMutation = useMutation({
        mutationFn: createProduct,
        onSuccess: async () => {
            setName('');
            setStock('');
            setPrice('');
            setIsError(false);
            setStatus('Product created!');
            await queryClient.invalidateQueries({queryKey: queryKeys.products});
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const deleteMutation = useMutation({
        mutationFn: deleteProduct,
        onSuccess: async (_data, productId) => {
            setIsError(false);
            setStatus(`Deleted product ${productId}`);
            await queryClient.invalidateQueries({queryKey: queryKeys.products});
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const handleCreate = () => {
        if (!name.trim() || stock === '' || price === '') {
            setIsError(true);
            setStatus('Please fill in all fields.');
            return;
        }
        createMutation.mutate({
            name: name.trim(),
            stock: Number(stock),
            price: Number(price),
        });
    };

    const handleDelete = (productId: number) => {
        if (!window.confirm('Delete this product?')) return;
        deleteMutation.mutate(productId);
    };

    const products = productsQuery.data ?? [];

    return (
        <PanelSection title="Products">
            <Group align="flex-end" grow preventGrowOverflow={false} wrap="wrap">
                <TextInput
                    label="Product name"
                    placeholder="Product name"
                    value={name}
                    onChange={(e) => setName(e.currentTarget.value)}
                />
                <NumberInput
                    label="Stock"
                    placeholder="Stock"
                    value={stock}
                    onChange={setStock}
                    min={0}
                />
                <NumberInput
                    label="Price"
                    placeholder="Price"
                    value={price}
                    onChange={setPrice}
                    min={0}
                    decimalScale={2}
                />
                <Button
                    leftSection={<IconPlus size={16} />}
                    variant="gradient"
                    gradient={{from: 'teal', to: 'cyan', deg: 90}}
                    onClick={handleCreate}
                    loading={createMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Add Product
                </Button>
                <Button
                    leftSection={<IconRefresh size={16} />}
                    variant="light"
                    color="cyan"
                    onClick={() => productsQuery.refetch()}
                    loading={productsQuery.isFetching}
                    style={{flex: '0 0 auto'}}
                >
                    Refresh
                </Button>
            </Group>

            <StatusText
                message={
                    status
                    || (productsQuery.isError ? (productsQuery.error as Error).message : undefined)
                    || (productsQuery.isSuccess ? `Loaded ${products.length} products` : undefined)
                }
                error={isError || productsQuery.isError}
            />

            <Table.ScrollContainer minWidth={560}>
                <Table highlightOnHover withTableBorder>
                    <Table.Thead>
                        <Table.Tr>
                            <Table.Th>ID</Table.Th>
                            <Table.Th>Name</Table.Th>
                            <Table.Th>Stock</Table.Th>
                            <Table.Th>Price</Table.Th>
                            <Table.Th />
                        </Table.Tr>
                    </Table.Thead>
                    <Table.Tbody>
                        {products.length === 0 ? (
                            <Table.Tr>
                                <Table.Td colSpan={5}>No products yet</Table.Td>
                            </Table.Tr>
                        ) : (
                            products.map((product) => (
                                <Table.Tr key={product.id}>
                                    <Table.Td>
                                        <Badge color="teal" variant="light">{product.id}</Badge>
                                    </Table.Td>
                                    <Table.Td>{product.name}</Table.Td>
                                    <Table.Td>{product.stock}</Table.Td>
                                    <Table.Td>{product.price}</Table.Td>
                                    <Table.Td>
                                        <ActionIcon
                                            color="red"
                                            variant="filled"
                                            aria-label={`Delete product ${product.id}`}
                                            loading={deleteMutation.isPending && deleteMutation.variables === product.id}
                                            onClick={() => handleDelete(product.id)}
                                        >
                                            <IconTrash size={16} />
                                        </ActionIcon>
                                    </Table.Td>
                                </Table.Tr>
                            ))
                        )}
                    </Table.Tbody>
                </Table>
            </Table.ScrollContainer>
        </PanelSection>
    );
}
