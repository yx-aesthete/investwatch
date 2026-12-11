import { useEffect, useState } from 'react';

export interface ApiData<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function errorMessage(err: unknown): string {
  return err instanceof Error ? err.message : 'Nieznany błąd.';
}

/** Pobiera dane przy każdej zmianie `key`; odpowiedzi spóźnione po zmianie klucza są ignorowane. */
export function useApiData<T>(fetcher: () => Promise<T>, key: string): ApiData<T> {
  const [state, setState] = useState<ApiData<T>>({ data: null, loading: true, error: null });

  useEffect(() => {
    let active = true;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    fetcher()
      .then((data) => {
        if (active) setState({ data, loading: false, error: null });
      })
      .catch((err: unknown) => {
        if (active) setState((prev) => ({ ...prev, loading: false, error: errorMessage(err) }));
      });
    return () => {
      active = false;
    };
    // Celowo zależymy tylko od klucza: fetcher jest tworzony na nowo przy każdym renderze.
  }, [key]);

  return state;
}
