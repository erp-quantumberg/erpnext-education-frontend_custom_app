import time
import requests
from frappe.utils import cstr


class ProviderError(Exception):
    pass


def _s(v, d=''):
    if v is None:
        return d
    return cstr(v)


PROVIDERS = {
    'OpenAI': {'kind': 'openai', 'base_url': 'https://api.openai.com/v1', 'key_required': True},
    'OpenAI Compatible': {'kind': 'openai', 'base_url': '', 'key_required': True},
    'Google Gemini': {'kind': 'openai', 'base_url': 'https://generativelanguage.googleapis.com/v1beta/openai', 'key_required': True},
    'Groq': {'kind': 'openai', 'base_url': 'https://api.groq.com/openai/v1', 'key_required': True},
    'DeepSeek': {'kind': 'openai', 'base_url': 'https://api.deepseek.com/v1', 'key_required': True},
    'OpenRouter': {'kind': 'openai', 'base_url': 'https://openrouter.ai/api/v1', 'key_required': True},
    'Mistral': {'kind': 'openai', 'base_url': 'https://api.mistral.ai/v1', 'key_required': True},
    'xAI': {'kind': 'openai', 'base_url': 'https://api.x.ai/v1', 'key_required': True},
    'Together AI': {'kind': 'openai', 'base_url': 'https://api.together.xyz/v1', 'key_required': True},
    'Fireworks AI': {'kind': 'openai', 'base_url': 'https://api.fireworks.ai/inference/v1', 'key_required': True},
    'Ollama (local)': {'kind': 'openai', 'base_url': 'http://localhost:11434/v1', 'key_required': False},
    'LM Studio (local)': {'kind': 'openai', 'base_url': 'http://localhost:1234/v1', 'key_required': False},
    'Anthropic': {'kind': 'anthropic', 'base_url': 'https://api.anthropic.com/v1', 'key_required': True},
}


def provider_config(name):
    name = _s(name, 'OpenAI').strip() or 'OpenAI'
    return PROVIDERS.get(name, PROVIDERS['OpenAI'])


def _normalize_base(base):
    base = _s(base).strip().rstrip('/')
    # normalize: if user pasted a full endpoint, strip it
    for suffix in ('/chat/completions', '/models', '/messages', '/embeddings'):
        if base.lower().endswith(suffix):
            base = base[: -len(suffix)]
            base = base.rstrip('/')
    return base


def resolve_base_url(settings):
    base = _s(settings.get('base_url')).strip()
    if not base:
        base = provider_config(settings.get('provider')).get('base_url') or ''
    return _normalize_base(base)


def embedding_settings(settings):
    """Resolve embedding config from the same Ask Doubt Settings doctype."""
    chat_provider = _s(settings.get('provider'), 'OpenAI').strip() or 'OpenAI'
    chosen = _s(settings.get('embedding_provider')).strip()
    same_as_chat = (not chosen or chosen == 'Same as chat provider' or chosen == chat_provider)
    provider = chat_provider if same_as_chat else chosen

    api_key = _s(settings.get('embedding_api_key')).strip()
    if not api_key and same_as_chat:
        api_key = _s(settings.get('api_key')).strip()
    base_url = _s(settings.get('embedding_base_url')).strip()
    if not base_url and same_as_chat:
        base_url = _s(settings.get('base_url')).strip()

    return {
        'provider': provider,
        'model': _s(settings.get('embedding_model')).strip(),
        'api_key': api_key,
        'base_url': base_url,
        'same_as_chat': bool(same_as_chat),
    }


def resolve_embedding_base_url(settings, cfg=None):
    cfg = cfg or embedding_settings(settings)
    base = _s(cfg.get('base_url')).strip()
    if not base:
        base = provider_config(cfg.get('provider')).get('base_url') or ''
    return _normalize_base(base)


def _extract_error_detail(body):
    if not body:
        return ''
    try:
        data = body if isinstance(body, dict) else __import__('json').loads(body)
    except Exception:
        # plain text
        text = cstr(body).strip()
        return text[:200]
    if isinstance(data, dict):
        err = data.get('error')
        if isinstance(err, dict):
            msg = err.get('message') or err.get('type') or ''
            return cstr(msg).strip()[:200]
        if isinstance(err, str):
            return err.strip()[:200]
        msg = data.get('message') or data.get('detail')
        if msg:
            return cstr(msg).strip()[:200]
    return ''


def _plain_error(status, body=''):
    detail = _extract_error_detail(body)
    text = ((body or '') + ' ' + detail).lower()
    if status in (401, 403):
        return detail or 'The API key was refused.'
    if status == 404:
        # give the real detail when available (e.g. model not found / invalid url)
        if detail:
            return detail
        return 'Model or base URL not found. Check the model name and base URL.'
    if status == 429:
        return detail or 'Rate limit or quota reached at the provider.'
    if status >= 500:
        return detail or 'The provider is having problems.'
    return detail or 'The provider rejected the request.'


def test_connection(settings):
    provider = _s(settings.get('provider'), 'OpenAI').strip() or 'OpenAI'
    model = _s(settings.get('model')).strip()
    cfg = provider_config(provider)
    base_url = resolve_base_url(settings)
    api_key = _s(settings.get('api_key')).strip()
    t0 = time.time()
    if not model:
        return {'ok': False, 'message': 'Model is required.', 'provider': provider, 'model': model}
    if cfg['key_required'] and not api_key:
        return {'ok': False, 'message': 'No API key is saved yet.', 'provider': provider, 'model': model}
    if not base_url:
        return {'ok': False, 'message': 'Base URL is required for this provider.', 'provider': provider, 'model': model}

    try:
        if cfg['kind'] == 'anthropic':
            url = base_url + '/messages'
            headers = {'x-api-key': api_key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'}
            payload = {'model': model, 'max_tokens': 20, 'messages': [{'role': 'user', 'content': 'Reply with OK'}]}
        else:
            url = base_url + '/chat/completions'
            headers = {'Content-Type': 'application/json'}
            if api_key:
                headers['Authorization'] = 'Bearer ' + api_key
            payload = {'model': model, 'messages': [{'role': 'user', 'content': 'Reply with OK'}], 'max_tokens': 20}
        resp = requests.post(url, headers=headers, json=payload, timeout=20)
    except requests.exceptions.Timeout:
        return {'ok': False, 'message': 'The provider did not answer in time.', 'provider': provider, 'model': model, 'ms': int((time.time()-t0)*1000)}
    except requests.exceptions.RequestException:
        return {'ok': False, 'message': 'Could not reach the provider. Check base URL / internet.', 'provider': provider, 'model': model, 'ms': int((time.time()-t0)*1000)}

    ms = int((time.time()-t0)*1000)
    if resp.status_code >= 400:
        msg = _plain_error(resp.status_code, resp.text)
        # add a small hint for 404
        if resp.status_code == 404 and not _extract_error_detail(resp.text):
            msg = f'Model or base URL not found (404). URL: {url}'
        return {'ok': False, 'message': msg, 'provider': provider, 'model': model, 'ms': ms, 'status': resp.status_code, 'url': url}
    return {'ok': True, 'message': 'Connection works.', 'provider': provider, 'model': model, 'ms': ms}


def fetch_models(settings):
    provider = _s(settings.get('provider'), 'OpenAI').strip() or 'OpenAI'
    cfg = provider_config(provider)
    base_url = resolve_base_url(settings)
    api_key = _s(settings.get('api_key')).strip()
    t0 = time.time()
    if cfg['key_required'] and not api_key:
        return {'ok': False, 'message': 'No API key is saved yet.', 'models': [], 'count': 0, 'provider': provider}
    if not base_url:
        return {'ok': False, 'message': 'Base URL is required for this provider.', 'models': [], 'count': 0, 'provider': provider}

    url = base_url + '/models'
    headers = {}
    if cfg['kind'] == 'anthropic':
        headers['x-api-key'] = api_key
        headers['anthropic-version'] = '2023-06-01'
    elif api_key:
        headers['Authorization'] = 'Bearer ' + api_key
    try:
        resp = requests.get(url, headers=headers, timeout=20)
    except requests.exceptions.Timeout:
        return {'ok': False, 'message': 'The provider did not answer in time.', 'models': [], 'count': 0, 'provider': provider}
    except requests.exceptions.RequestException:
        return {'ok': False, 'message': 'Could not reach the provider. Check base URL / internet.', 'models': [], 'count': 0, 'provider': provider}

    ms = int((time.time()-t0)*1000)
    if resp.status_code >= 400:
        msg = _plain_error(resp.status_code, resp.text)
        if resp.status_code == 404 and not _extract_error_detail(resp.text):
            msg = f'Model list not found (404). URL: {url}'
        return {'ok': False, 'message': msg, 'models': [], 'count': 0, 'provider': provider, 'ms': ms, 'status': resp.status_code, 'url': url}

    try:
        data = resp.json()
    except Exception:
        return {'ok': False, 'message': 'Could not read models response.', 'models': [], 'count': 0, 'provider': provider, 'ms': ms}

    rows = data if isinstance(data, list) else (data.get('data') or data.get('models') or [])
    models = []
    for row in (rows or []):
        mid = ''
        if isinstance(row, dict):
            mid = row.get('id') or row.get('name') or ''
        else:
            mid = row
        mid = _s(mid).strip()
        if mid.startswith('models/'):
            mid = mid[7:]
        if mid and mid not in models:
            models.append(mid)
        if len(models) >= 200:
            break
    models.sort()
    return {'ok': True, 'models': models, 'count': len(models), 'provider': provider, 'ms': ms}


def test_embedding_connection(settings):
    cfg = embedding_settings(settings)
    provider = cfg['provider']
    model = cfg['model']
    t0 = time.time()
    if not model:
        return {'ok': False, 'message': 'Embedding Model is required.', 'provider': provider, 'model': model}
    if provider in ('Groq', 'Anthropic'):
        return {
            'ok': False,
            'message': f'{provider} does not provide an embeddings API. Choose OpenAI, Gemini, OpenRouter, Mistral, Together AI, Fireworks AI, or a local provider.',
            'provider': provider,
            'model': model,
        }

    base_url = resolve_embedding_base_url(settings, cfg)
    pcfg = provider_config(provider)
    if not base_url:
        return {'ok': False, 'message': 'Embedding Base URL is required for this provider.', 'provider': provider, 'model': model}
    if pcfg['key_required'] and not cfg['api_key']:
        return {'ok': False, 'message': 'No embedding API key is saved yet. Leave it blank only when provider is Same as chat provider.', 'provider': provider, 'model': model}

    url = base_url + '/embeddings'
    headers = {'Content-Type': 'application/json'}
    if cfg['api_key']:
        headers['Authorization'] = 'Bearer ' + cfg['api_key']
    payload = {'model': model, 'input': 'Class notes test.'}
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=20)
    except requests.exceptions.Timeout:
        return {'ok': False, 'message': 'The embedding provider did not answer in time.', 'provider': provider, 'model': model, 'url': url}
    except requests.exceptions.RequestException:
        return {'ok': False, 'message': 'Could not reach the embedding provider. Check base URL / internet.', 'provider': provider, 'model': model, 'url': url}

    ms = int((time.time() - t0) * 1000)
    if resp.status_code >= 400:
        msg = _plain_error(resp.status_code, resp.text)
        if resp.status_code == 404 and not _extract_error_detail(resp.text):
            msg = f'Embedding model or base URL not found (404). URL: {url}'
        return {'ok': False, 'message': msg, 'provider': provider, 'model': model, 'ms': ms, 'status': resp.status_code, 'url': url}

    try:
        rows = (resp.json() or {}).get('data') or []
        vector = rows[0].get('embedding') if rows else []
        dimensions = len(vector) if isinstance(vector, list) else 0
    except Exception:
        dimensions = 0
    return {
        'ok': True,
        'message': 'Embedding works.',
        'provider': provider,
        'model': model,
        'dimensions': dimensions,
        'ms': ms,
    }


def get_embeddings(settings, texts, model=None):
    """Return list of vectors (list[float]) or [] on failure. Uses OpenAI-compatible /embeddings."""
    if not texts:
        return []
    cfg = embedding_settings(settings)
    provider = cfg['provider']
    pcfg = provider_config(provider)
    base_url = resolve_embedding_base_url(settings, cfg)
    api_key = cfg['api_key']
    model = _s(model or cfg['model']).strip()
    if not model or not base_url:
        return []
    if pcfg['key_required'] and not api_key:
        return []
    if provider in ('Groq', 'Anthropic'):
        return []  # no embeddings API

    url = base_url + '/embeddings'
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = 'Bearer ' + api_key
    # batch to avoid huge payloads
    vectors = []
    batch_size = 16
    for i in range(0, len(texts), batch_size):
        batch = [t[:6000] for t in texts[i:i+batch_size]]
        payload = {'model': model, 'input': batch if len(batch) > 1 else batch[0]}
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=40)
        except Exception:
            return []
        if resp.status_code >= 400:
            return []
        try:
            data = resp.json() or {}
        except Exception:
            return []
        rows = data.get('data') or []
        # rows may be unordered; sort by index
        rows = sorted(rows, key=lambda x: x.get('index', 0))
        for row in rows:
            emb = row.get('embedding')
            if isinstance(emb, list):
                vectors.append(emb)
            else:
                return []
    return vectors
