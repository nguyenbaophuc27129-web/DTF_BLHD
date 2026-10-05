/**
 * STEG-SHIELD — Hàng đợi offline (IndexedDB)
 *
 * Mất mạng khi nộp báo cáo → lưu payload vào IndexedDB (dữ liệu đã MÃ HÓA
 * sẵn trong ảnh stego — hàng đợi chỉ giữ lại đúng thứ sẽ gửi).
 * Có mạng lại → tự gửi tuần tự, xóa mục thành công.
 *
 * Key-store: "steg-shield-queue", object store "pending".
 */

const DB_NAME = 'steg-shield-queue'
const STORE = 'pending'
const DB_VERSION = 1

export interface QueuedSubmission {
  id?: number // auto-increment
  created_at: string
  payload: {
    school_slug: string
    stego_image: string
    image_sha256: string
    challenge: string
    pre_level: number | null
    evidence_count: number
    client_meta?: Record<string, unknown>
  }
}

function openDB(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION)
    req.onupgradeneeded = () => {
      if (!req.result.objectStoreNames.contains(STORE)) {
        req.result.createObjectStore(STORE, { keyPath: 'id', autoIncrement: true })
      }
    }
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
  })
}

async function tx<T>(
  mode: IDBTransactionMode,
  run: (store: IDBObjectStore) => IDBRequest<T>
): Promise<T> {
  const db = await openDB()
  return new Promise<T>((resolve, reject) => {
    const t = db.transaction(STORE, mode)
    const req = run(t.objectStore(STORE))
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
    t.oncomplete = () => db.close()
  })
}

export async function enqueueSubmission(payload: QueuedSubmission['payload']): Promise<void> {
  await tx('readwrite', (store) =>
    store.add({
      created_at: new Date().toISOString(),
      payload,
    } as QueuedSubmission) as unknown as IDBRequest<unknown>
  )
}

export async function listQueued(): Promise<QueuedSubmission[]> {
  return tx<QueuedSubmission[]>('readonly', (store) => store.getAll() as IDBRequest<QueuedSubmission[]>)
}

export async function dequeueSubmission(id: number): Promise<void> {
  await tx('readwrite', (store) => store.delete(id) as unknown as IDBRequest<unknown>)
}

export async function countQueued(): Promise<number> {
  return tx<number>('readonly', (store) => store.count())
}
