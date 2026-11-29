import {Text} from '@mantine/core';

interface StatusTextProps {
    message?: string;
    error?: boolean;
}

export function StatusText({message, error}: StatusTextProps) {
    if (!message) return null;

    return (
        <Text size="sm" fw={600} c={error ? 'red.4' : 'teal.3'} mb="xs">
            {message}
        </Text>
    );
}
