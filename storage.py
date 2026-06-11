from supabase import create_client
from config import SUPABASE_URL as _URL, SUPABASE_KEY as _KEY

_client = None


def _db():
    global _client
    if _client is None:
        _client = create_client(_URL, _KEY)
    return _client


def load_records() -> list:
    try:
        res = _db().table('clientes').select('data').order('created_at', desc=True).execute()
        return [row['data'] for row in res.data]
    except Exception as e:
        print(f'[storage] load error: {e}')
        return []


def save_record(record: dict) -> None:
    try:
        _db().table('clientes').upsert({'id': record['id'], 'data': record}).execute()
    except Exception as e:
        print(f'[storage] save error: {e}')


def delete_record(record_id: str) -> None:
    try:
        _db().table('clientes').delete().eq('id', record_id).execute()
    except Exception as e:
        print(f'[storage] delete error: {e}')
