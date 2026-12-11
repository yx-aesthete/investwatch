import type { Api, LiveSubscribe } from '../types';
import { httpApi } from './http';
import { mockApi, mockSubscribe } from './mock';
import { snapshotApi, snapshotSubscribe } from './snapshot';
import { socketSubscribe } from './socket';

/** VITE_MOCK=1 włącza dane przykładowe, żeby UI dało się obejrzeć bez backendu. */
export const IS_MOCK = __MOCK__;
/** VITE_SNAPSHOT=1: wersja demonstracyjna na zapisanych prawdziwych wynikach (hosting statyczny). */
export const IS_SNAPSHOT = __SNAPSHOT__;

export const api: Api = IS_SNAPSHOT ? snapshotApi : IS_MOCK ? mockApi : httpApi;
export const subscribeLive: LiveSubscribe = IS_SNAPSHOT ? snapshotSubscribe : IS_MOCK ? mockSubscribe : socketSubscribe;

export { SNAPSHOT_DATE } from './snapshot';
export { ApiError } from './http';
