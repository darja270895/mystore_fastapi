import {useState} from 'react';
import {Container, Stack, Tabs, Text, Title} from '@mantine/core';
import {
    IconPackage,
    IconReceipt,
    IconShoppingCart,
    IconUsers,
} from '@tabler/icons-react'; ///read about!
import {UsersPanel} from './UsersPanel';
import {ProductsPanel} from './ProductsPanel';
import {CardPanel} from './CardPanel';
import {PurchasesPanel} from './PurchasesPanel';

type TabValue = 'users' | 'products' | 'card' | 'purchases';

export function AdminPanelPage() {
    const [tab, setTab] = useState<TabValue>('users');

    return (
        <Container size="lg" py="xl">
            <Stack gap="xl">
                <Stack gap={4}>
                    <Title order={2} c="gray.0">
                        Admin Panel
                    </Title>
                    <Text c="dimmed" size="sm">
                        Manage users, products, card, and purchases from one place.
                    </Text>
                </Stack>

                <Tabs
                    value={tab}
                    onChange={(value) => setTab((value as TabValue) || 'users')}
                    variant="pills"
                    radius="md"
                    color="cyan"
                >
                    <Tabs.List mb="md">
                        <Tabs.Tab value="users" leftSection={<IconUsers size={16} />}>
                            Users
                        </Tabs.Tab>
                        <Tabs.Tab value="products" leftSection={<IconPackage size={16} />}>
                            Products
                        </Tabs.Tab>
                        <Tabs.Tab value="card" leftSection={<IconShoppingCart size={16} />}>
                            Card
                        </Tabs.Tab>
                        <Tabs.Tab value="purchases" leftSection={<IconReceipt size={16} />}>
                            Purchases
                        </Tabs.Tab>
                    </Tabs.List>

                    <Tabs.Panel value="users">
                        <UsersPanel />
                    </Tabs.Panel>
                    <Tabs.Panel value="products">
                        <ProductsPanel />
                    </Tabs.Panel>
                    <Tabs.Panel value="card">
                        <CardPanel active={tab === 'card'} />
                    </Tabs.Panel>
                    <Tabs.Panel value="purchases">
                        <PurchasesPanel active={tab === 'purchases'} />
                    </Tabs.Panel>
                </Tabs>
            </Stack>
        </Container>
    );
}

export default AdminPanelPage;
