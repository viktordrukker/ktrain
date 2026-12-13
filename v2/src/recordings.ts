/** Parent's own voice recordings, stored in this browser (IndexedDB). They override the generated clips. */
import type { Lang } from "./content";

const DB = "ktrain2-voice";
const STORE = "clips";
let dbp: Promise<IDBDatabase> | null = null;

function db(): Promise<IDBDatabase> {
  if (!dbp)
    dbp = new Promise((resolve, reject) => {
      const r = indexedDB.open(DB, 1);
      r.onupgradeneeded = () => r.result.createObjectStore(STORE);
      r.onsuccess = () => resolve(r.result);
      r.onerror = () => reject(r.error);
    });
  return dbp;
}

function tx<T>(mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  return db().then(
    (d) =>
      new Promise<T>((resolve, reject) => {
        const req = fn(d.transaction(STORE, mode).objectStore(STORE));
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
      }),
  );
}

let known: Set<string> | null = null;

export async function listRecordings(): Promise<Set<string>> {
  if (!known) {
    try {
      known = new Set((await tx("readonly", (s) => s.getAllKeys())) as string[]);
    } catch {
      known = new Set();
    }
  }
  return known;
}

export async function getRecording(lang: Lang, name: string): Promise<Blob | null> {
  const k = `${lang}/${name}`;
  const set = await listRecordings();
  if (!set.has(k)) return null;
  return ((await tx("readonly", (s) => s.get(k))) as Blob) ?? null;
}

export async function putRecording(lang: Lang, name: string, blob: Blob) {
  const k = `${lang}/${name}`;
  await tx("readwrite", (s) => s.put(blob, k));
  (await listRecordings()).add(k);
}

export async function deleteRecording(lang: Lang, name: string) {
  const k = `${lang}/${name}`;
  await tx("readwrite", (s) => s.delete(k));
  (await listRecordings()).delete(k);
}
