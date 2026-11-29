import {useState} from 'react';
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query'; //read about!
import {Badge, Button, Group, Table, TextInput} from '@mantine/core';
import {IconPlus, IconRefresh} from '@tabler/icons-react'; ///read about!
import {createUser, fetchUsers} from '../../api/users';
import {queryKeys} from '../../api/queryKeys';
import {PanelSection} from './PanelSection';
import {StatusText} from './StatusText';

export function UsersPanel() {
    const queryClient = useQueryClient();
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [status, setStatus] = useState('');
    const [isError, setIsError] = useState(false);

    const usersQuery = useQuery({
        queryKey: queryKeys.users,
        queryFn: fetchUsers,
    });

    const createMutation = useMutation({
        mutationFn: createUser,
        onSuccess: async () => {
            setName('');
            setEmail('');
            setIsError(false);
            setStatus('User created!');
            await queryClient.invalidateQueries({queryKey: queryKeys.users});
        },
        onError: (error: Error) => {
            setIsError(true);
            setStatus(error.message);
        },
    });

    const handleCreate = () => {
        if (!name.trim() || !email.trim()) {
            setIsError(true);
            setStatus('Please fill in all fields.');
            return;
        }
        createMutation.mutate({name: name.trim(), email: email.trim()});
    };

    const users = usersQuery.data ?? [];

    return (
        <PanelSection title="Users">
            <Group align="flex-end" grow preventGrowOverflow={false} wrap="wrap">
                <TextInput
                    label="Name"
                    placeholder="Name"
                    value={name}
                    onChange={(e) => setName(e.currentTarget.value)}
                />
                <TextInput
                    label="Email"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.currentTarget.value)}
                />
                <Button
                    leftSection={<IconPlus size={16} />}
                    variant="gradient"
                    gradient={{from: 'teal', to: 'cyan', deg: 90}}
                    onClick={handleCreate}
                    loading={createMutation.isPending}
                    style={{flex: '0 0 auto'}}
                >
                    Add User
                </Button>
                <Button
                    leftSection={<IconRefresh size={16} />}
                    variant="light"
                    color="cyan"
                    onClick={() => usersQuery.refetch()}
                    loading={usersQuery.isFetching}
                    style={{flex: '0 0 auto'}}
                >
                    Refresh
                </Button>
            </Group>

            <StatusText
                message={
                    status
                    || (usersQuery.isError ? (usersQuery.error as Error).message : undefined)
                    || (usersQuery.isSuccess ? `Loaded ${users.length} users` : undefined)
                }
                error={isError || usersQuery.isError}
            />

            <Table.ScrollContainer minWidth={480}>
                <Table highlightOnHover withTableBorder withColumnBorders={false}>
                    <Table.Thead>
                        <Table.Tr>
                            <Table.Th>ID</Table.Th>
                            <Table.Th>Name</Table.Th>
                            <Table.Th>Email</Table.Th>
                        </Table.Tr>
                    </Table.Thead>
                    <Table.Tbody>
                        {users.length === 0 ? (
                            <Table.Tr>
                                <Table.Td colSpan={3}>No users yet</Table.Td>
                            </Table.Tr>
                        ) : (
                            users.map((user) => (
                                <Table.Tr key={user.id}>
                                    <Table.Td>
                                        <Badge color="teal" variant="light">{user.id}</Badge>
                                    </Table.Td>
                                    <Table.Td>{user.name}</Table.Td>
                                    <Table.Td>{user.email}</Table.Td>
                                </Table.Tr>
                            ))
                        )}
                    </Table.Tbody>
                </Table>
            </Table.ScrollContainer>
        </PanelSection>
    );
}
