import {Box, Stack, Text} from '@mantine/core';
import type {LiveLogEntry} from '../../hooks/useEventSource';
import {StatusText} from './StatusText';

interface LiveLogProps {
    title: string;
    status: string;
    isError?: boolean;
    entries: LiveLogEntry[];
}

export function LiveLog({title, status, isError, entries}: LiveLogProps) {
    return (
        <Stack gap="xs" mt="xl" pt="md" style={{borderTop: '1px solid rgba(200, 220, 230, 0.12)'}}>
            <Text fw={600} c="gray.1" size="md">{title}</Text>
            <StatusText message={status} error={isError} />
            <Box
                style={{
                    maxHeight: 220,
                    overflowY: 'auto',
                    padding: '12px 14px',
                    borderRadius: 10,
                    background: 'rgba(17, 35, 47, 0.55)',
                    fontFamily: 'ui-monospace, Consolas, monospace',
                    fontSize: '0.82rem',
                    textAlign: 'left',
                }}
            >
                {entries.length === 0 ? (
                    <Text size="sm" c="dimmed">No events yet</Text>
                ) : (
                    entries.map((entry) => (
                        <Box
                            key={entry.id}
                            py={4}
                            style={{borderBottom: '1px solid rgba(200, 220, 230, 0.08)'}}
                        >
                            <Text size="xs" c="gray.3" style={{fontFamily: 'inherit'}}>
                                {entry.text}
                            </Text>
                        </Box>
                    ))
                )}
            </Box>
        </Stack>
    );
}
