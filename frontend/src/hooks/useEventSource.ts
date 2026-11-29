import {useEffect, useState} from 'react';
import {API_BASE} from '../api/client';

export interface LiveLogEntry {
    id: number;
    text: string;
}

interface UseEventSourceOptions {
    path: string;
    enabled: boolean;
    eventNames: string[];
    onEvent?: (eventName: string, data: string) => void;
}

export function useEventSource({
    path,
    enabled,
    eventNames,
    onEvent,
}: UseEventSourceOptions) {
    const [status, setStatus] = useState('Disconnected');
    const [isError, setIsError] = useState(false);
    const [log, setLog] = useState<LiveLogEntry[]>([]);

    useEffect(() => {
        if (!enabled) {
            setStatus('Disconnected');
            setIsError(false);
            return;
        }

        setStatus('Connecting...');
        setIsError(false);

        const source = new EventSource(`${API_BASE}${path}`);

        const append = (line: string) => {
            const stamp = new Date().toLocaleTimeString();
            setLog((prev) => [{id: Date.now() + Math.random(), text: `${stamp}  ${line}`}, ...prev].slice(0, 80));
        };

        source.addEventListener('ready', (ev) => {
            setStatus('Connected — waiting for events');
            setIsError(false);
            append(`ready ${(ev as MessageEvent).data}`);
        });

        for (const name of eventNames) {
            source.addEventListener(name, (ev) => {
                const data = (ev as MessageEvent).data as string;
                append(`${name} ${data}`);
                onEvent?.(name, data);
            });
        }

        source.addEventListener('ping', () => {
            // keepalive
        });

        source.onerror = () => {
            setStatus('SSE connection error / reconnecting...');
            setIsError(true);
        };

        return () => {
            source.close();
            setStatus('Disconnected');
            setIsError(false);
        };
        // onEvent intentionally omitted — callers should stabilize with useEffectEvent/ref if needed
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [path, enabled, eventNames.join(',')]);

    return {status, isError, log, clearLog: () => setLog([])};
}
