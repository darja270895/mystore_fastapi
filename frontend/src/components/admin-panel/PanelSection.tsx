import {Box, Stack, Text, Title} from '@mantine/core';
import type {ReactNode} from 'react';

interface PanelSectionProps {
    title: string;
    description?: ReactNode;
    children: ReactNode;
}

export function PanelSection({title, description, children}: PanelSectionProps) {
    return (
        <Box className="dashboard-section" style={{position: 'relative', textAlign: 'left'}}>
            <Stack gap="md">
                <Stack gap={4}>
                    <Title order={3} c="gray.0">{title}</Title>
                    {description ? (
                        <Text size="sm" c="dimmed" maw={720}>
                            {description}
                        </Text>
                    ) : null}
                </Stack>
                {children}
            </Stack>
        </Box>
    );
}
