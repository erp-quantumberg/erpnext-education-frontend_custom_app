import json
import math
import re
import hashlib

import frappe
import requests
from frappe.utils import cstr

from frontend_custom_app.api.permissions import get_student_record, is_student_portal


# -------------------------
# helpers
# -------------------------

def _clean(text):
    text = cstr(text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _norm(v):
    return cstr(v).strip().lower()


def _json_loads(value, default=None):
    if default is None:
        default = []
    if isinstance(value, (list, dict)):
        return value
    raw = cstr(value).strip()
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def _safe_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return default


def _get_settings():
    if not frappe.db.exists("DocType", "Ask Doubt Settings"):
        return {}
    doc = frappe.get_single("Ask Doubt Settings")
    data = doc.as_dict()
    try:
        data["api_key"] = doc.get_password("api_key") or ""
    except Exception:
        data["api_key"] = cstr(data.get("api_key") or "")
    try:
        data["embedding_api_key"] = doc.get_password("embedding_api_key") or ""
    except Exception:
        data["embedding_api_key"] = cstr(data.get("embedding_api_key") or "")
    return data


def _require_student():
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Please login to continue.", frappe.PermissionError)
    if not is_student_portal(user):
        frappe.throw("This feature is available to students only.", frappe.PermissionError)
    student = get_student_record(user)
    if not student:
        frappe.throw("Your account is not linked to a student record.", frappe.PermissionError)
    return student


def _student_scope(student_name):
    row = frappe.db.get_value(
        "Student",
        student_name,
        ["name", "student_name", "first_name", "standard", "division", "user", "student_email_id"],
        as_dict=True,
    ) or {}
    # enrollment context (latest)
    enrollment = frappe.get_all(
        "Program Enrollment",
        filters={"student": student_name},
        fields=["program", "academic_year", "academic_term", "student_batch_name", "student_category"],
        order_by="creation desc",
        limit_page_length=1,
    )
    program = ""
    academic_year = ""
    academic_term = ""
    if enrollment:
        e = enrollment[0]
        program = cstr(e.get("program") or "")
        academic_year = cstr(e.get("academic_year") or "")
        academic_term = cstr(e.get("academic_term") or "")

    standard = cstr(row.get("standard") or "")
    division = cstr(row.get("division") or "")

    # fall back to program name for display/scope when standard empty
    if not standard and program:
        standard = cstr(frappe.db.get_value("Program", program, "program_name") or program)

    groups = frappe.get_all(
        "Student Group Student", filters={"student": student_name}, pluck="parent"
    )

    return {
        "student": student_name,
        "student_name": cstr(row.get("student_name") or row.get("first_name") or student_name),
        "standard": standard,
        "division": division,
        "program": program,
        "academic_year": academic_year,
        "academic_term": academic_term,
        "groups": groups,
    }


def _language():
    # prefer explicit user selection from custom_login translator widget cookie/local storage is client-side;
    # we accept language passed by client but default to english.
    # Also check frappe user language as fallback.
    lang = cstr(getattr(frappe.local, "lang", None) or "en")
    return lang or "en"


# -------------------------
# knowledge retrieval (lightweight keyword RAG)
# -------------------------

STOPWORDS = {
    "a","an","and","are","as","at","be","by","can","do","for","from","has","have","how","i","if","in","is","it","its","me","my",
    "of","on","or","our","please","so","that","the","their","them","there","they","this","to","us","we","what","when","where","which",
    "who","why","will","with","you","your","about","also","but","get","into","more","not","than","up","use","much","many","explain",
    "tell","please","doubt","question","answer","mean","means","define"
}


def _tokens(text):
    words = re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\-\+\.]{1,}", cstr(text).lower())
    out = []
    for w in words:
        w = w.strip(".-+")
        if len(w) < 2 or w in STOPWORDS:
            continue
        out.append(w)
    # add simple bilingual-friendly fallback: keep unicode words too (for hindi/regional typed in latin not needed, but for devanagari tokens)
    for w in re.findall(r"[\u0900-\u0D7F]{2,}", cstr(text)):
        out.append(w)
    return out


def _chunk_text(text, chunk_size=900, overlap=120):
    text = _clean(text)
    if not text:
        return []
    chunk_size = max(300, min(int(chunk_size or 900), 3000))
    overlap = max(0, min(int(overlap or 120), chunk_size // 2))
    if len(text) <= chunk_size:
        return [text]
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(n, start + chunk_size)
        # try to cut on paragraph/sentence boundary
        window = text[start:end]
        cut = end
        if end < n:
            for sep in ["\n\n", "\n", ". ", "? ", "! "]:
                pos = window.rfind(sep)
                if pos > int(chunk_size * 0.55):
                    cut = start + pos + (0 if sep == "\n\n" else len(sep))
                    break
        chunk = text[start:cut].strip()
        if chunk:
            chunks.append(chunk)
        if cut >= n:
            break
        start = max(0, cut - overlap)
        if start >= cut:
            start = cut
    # dedupe adjacent
    out = []
    for c in chunks:
        if out and out[-1] == c:
            continue
        out.append(c)
    return out


def _read_attachment_text(file_url):
    if not file_url:
        return ""
    try:
        file_doc = frappe.get_doc("File", {"file_url": file_url})
    except Exception:
        try:
            name = frappe.db.get_value("File", {"file_url": file_url}, "name")
            file_doc = frappe.get_doc("File", name) if name else None
        except Exception:
            file_doc = None
    if not file_doc:
        return ""
    file_name = cstr(getattr(file_doc, "file_name", "") or "").lower()
    file_url_l = cstr(file_url).lower()
    # text-like
    if file_name.endswith(('.txt', '.md', '.csv')) or file_url_l.endswith(('.txt', '.md', '.csv')):
        try:
            return _clean(file_doc.get_content())
        except Exception:
            return ""
    # pdf
    if file_name.endswith('.pdf') or file_url_l.endswith('.pdf'):
        try:
            from frappe.utils.pdf import get_pdf as _get_pdf  # noqa
            # extract text using pypdf if available
            try:
                from pypdf import PdfReader
            except Exception:
                try:
                    from PyPDF2 import PdfReader  # type: ignore
                except Exception:
                    PdfReader = None
            if PdfReader is None:
                return ""
            path = file_doc.get_full_path()
            reader = PdfReader(path)
            parts = []
            for page in reader.pages[:40]:
                try:
                    parts.append(page.extract_text() or "")
                except Exception:
                    pass
            return _clean("\n".join(parts))
        except Exception:
            return ""
    return ""


def _source_text(source):
    parts = []
    title = cstr(source.get("title") or "").strip()
    subject = cstr(source.get("subject") or "").strip()
    topic = cstr(source.get("topic") or "").strip()
    if title:
        parts.append("Title: " + title)
    if subject:
        parts.append("Subject: " + subject)
    if topic:
        parts.append("Topic: " + topic)
    content = _clean(source.get("content") or "")
    if content:
        parts.append(content)
    # support multiple attachments (books/files)
    attachments = []
    att = cstr(source.get("attachment") or "").strip()
    if att:
        attachments.append(att)
    for row in (source.get("attachments") or []):
        f = cstr((row or {}).get("file") or "").strip()
        if f:
            attachments.append(f)
    seen = set()
    for f in attachments:
        if f in seen:
            continue
        seen.add(f)
        extracted = _read_attachment_text(f)
        if extracted:
            # cap per-file extraction to keep context manageable
            parts.append(extracted[:12000])
    return _clean("\n\n".join(parts))


def _matching_sources(scope):
    # scope by existing standard/division; fall back to program match when standard missing on source
    standard = _norm(scope.get("standard"))
    division = _norm(scope.get("division"))
    program = cstr(scope.get("program") or "").strip()

    rows = frappe.get_all(
        "Doubt Knowledge Source",
        filters={"enabled": 1},
        fields=["name", "title", "standard", "division", "program", "course", "subject", "topic", "attachment", "content", "reference_url", "youtube_url"],
        order_by="modified desc",
        limit_page_length=200,
    )
    # attach child table files
    for r in rows:
        try:
            r["attachments"] = frappe.get_all("Doubt Knowledge Source File", filters={"parent": r["name"], "parenttype": "Doubt Knowledge Source"}, fields=["file", "description"], order_by="idx asc") or []
        except Exception:
            r["attachments"] = []
    out = []
    for r in rows:
        r_std = _norm(r.get("standard"))
        r_div = _norm(r.get("division"))
        r_prog = cstr(r.get("program") or "").strip()
        # matching rules:
        # - if source has standard, it must match student's standard
        # - if source has division, it must match student's division
        # - if source has no standard but has program, match program
        # - if source has neither standard nor program, treat as general (allow)
        if r_std:
            if standard and r_std != standard:
                continue
            if not standard:
                # student has no standard but source is class-specific -> skip
                continue
        elif r_prog:
            if program and r_prog != program:
                continue
            if not program:
                continue
        # division filter
        if r_div and division and r_div != division:
            continue
        # if source division specified but student division unknown, allow only exact-empty? be safe: allow
        out.append(r)
    return out


def _score_chunk(chunk_text, query_tokens, question=''):
    if not query_tokens:
        return 0.0
    text_l = cstr(chunk_text).lower()
    tokens = _tokens(chunk_text)
    freq = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    score = 0.0
    matched = 0
    for qt in set(query_tokens):
        if qt in freq:
            matched += 1
            score += 1.2 + min(freq[qt], 4) * 0.15
        elif len(qt) > 3 and qt in text_l:
            matched += 1
            score += 0.45
    # phrase bonus (word-boundary to avoid matching "hi" inside "this/which")
    q = " ".join(query_tokens[:10]).strip()
    if q and len(q) >= 3:
        if re.search(r'(?<![a-z0-9\u0900-\u0D7F])' + re.escape(q) + r'(?![a-z0-9\u0900-\u0D7F])', text_l):
            score += 1.8
    # chapter/number intent boost (important for "chapter 5 name")
    qraw = cstr(question).lower()
    m = re.search(r'\b(chapter|ch|lesson|unit)\s*(\d+)\b', qraw)
    if m:
        num = m.group(2)
        if re.search(rf'\b(chapter|ch\.?|lesson|unit)\s*{re.escape(num)}\b', text_l) or re.search(rf'\b{re.escape(num)}\s*[\.:)\-]', text_l):
            score += 4.0
        # also boost lines containing chapter heading near number
        if num in text_l and ('chapter' in text_l or 'lesson' in text_l or 'unit' in text_l):
            score += 1.5
    # boost title-like/heading lines
    for line in cstr(chunk_text).splitlines()[:3]:
        ll = line.strip().lower()
        if len(ll) < 120 and any(k in ll for k in ('chapter', 'lesson', 'unit', 'contents', 'topic')):
            if any(qt in ll for qt in set(query_tokens)):
                score += 1.0
    # coverage bonus
    if query_tokens:
        score += (matched / max(1, len(set(query_tokens)))) * 1.2
    return score


def _find_chapter_chunks(question, source_text):
    m = re.search(r'\b(?:chapter|ch|lesson|unit)\s*(\d+)\b', cstr(question).lower())
    if not m:
        return []
    num = m.group(1)
    lines = cstr(source_text).splitlines()
    hits = []
    for i, line in enumerate(lines):
        ll = line.strip()
        if not ll:
            continue
        low = ll.lower()
        if re.search(rf'\b(?:chapter|ch\.?|lesson|unit)\s*{re.escape(num)}\b', low) or re.search(rf'^\s*{re.escape(num)}\s*[\.:)\-]\s+[A-Za-z]', ll):
            start = max(0, i - 1)
            end = min(len(lines), i + 8)
            block = "\n".join([x.strip() for x in lines[start:end] if x.strip()]).strip()
            if block:
                hits.append(block[:1200])
        if len(hits) >= 3:
            break
    # dedupe
    out = []
    seen = set()
    for h in hits:
        k = re.sub(r'\s+', ' ', h.lower())[:120]
        if k in seen:
            continue
        seen.add(k)
        out.append(h)
    return out


def _retrieve_context(scope, question, max_chars=12000):
    sources = _matching_sources(scope)
    query_tokens = _tokens(question)
    scored = []
    source_meta = {}
    for s in sources:
        text = _source_text(s)
        if not text:
            # still keep as reference-only source
            source_meta[s["name"]] = s
            continue
        source_meta[s["name"]] = s
        # direct chapter lookup boost
        for ch in _find_chapter_chunks(question, text):
            scored.append({"score": 8.0, "text": ch, "source": s})
        for chunk in _chunk_text(text, 1000, 150):
            sc = _score_chunk(chunk, query_tokens, question)
            scored.append({"score": sc, "text": chunk, "source": s})

    # keep only meaningful matches when query has tokens; avoid feeding random chunks
    has_query = len(query_tokens) > 0
    meaningful = [x for x in scored if x["score"] >= 1.2] if has_query else scored
    if not meaningful and scored:
        # fallback: take top few weak matches (better than nothing) but mark as weak by limiting
        meaningful = sorted(scored, key=lambda x: x["score"], reverse=True)[:2]

    meaningful.sort(key=lambda x: x["score"], reverse=True)
    top = meaningful[:6]
    parts = []
    used_sources = []
    seen = set()
    total = 0
    for item in top:
        t = item["text"].strip()
        if not t:
            continue
        if total + len(t) > max_chars:
            t = t[: max(0, max_chars - total)]
        meta = item["source"]
        label = cstr(meta.get("title") or meta.get("subject") or meta.get("name"))
        topic = cstr(meta.get("topic") or "").strip()
        prefix = f"[Source: {label}{(' | Topic: ' + topic) if topic else ''}]"
        block = f"{prefix}\n{t}"
        parts.append(block)
        total += len(t)
        sid = meta.get("name")
        if sid and sid not in seen:
            seen.add(sid)
            used_sources.append({
                "name": sid,
                "title": cstr(meta.get("title") or ""),
                "subject": cstr(meta.get("subject") or ""),
                "topic": cstr(meta.get("topic") or ""),
                "reference_url": cstr(meta.get("reference_url") or ""),
                "youtube_url": cstr(meta.get("youtube_url") or ""),
                "score": round(float(item.get("score") or 0), 2),
            })
        if total >= max_chars:
            break
    context = "\n\n---\n\n".join(parts)
    has_relevant = any((x.get("score") or 0) >= 1.2 for x in top)
    return context, used_sources, len(sources), has_relevant


# -------------------------
# LLM provider (simple, provider-agnostic, OpenAI-compatible + Anthropic)
# -------------------------

class DoubtProviderError(Exception):
    pass


def _provider_config(settings):
    provider = cstr(settings.get("provider") or "OpenAI").strip() or "OpenAI"
    defaults = {
        "OpenAI": ("https://api.openai.com/v1", True, "openai"),
        "OpenAI Compatible": ("", True, "openai"),
        "Google Gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", True, "openai"),
        "Groq": ("https://api.groq.com/openai/v1", True, "openai"),
        "DeepSeek": ("https://api.deepseek.com/v1", True, "openai"),
        "OpenRouter": ("https://openrouter.ai/api/v1", True, "openai"),
        "Mistral": ("https://api.mistral.ai/v1", True, "openai"),
        "xAI": ("https://api.x.ai/v1", True, "openai"),
        "Together AI": ("https://api.together.xyz/v1", True, "openai"),
        "Fireworks AI": ("https://api.fireworks.ai/inference/v1", True, "openai"),
        "Ollama (local)": ("http://localhost:11434/v1", False, "openai"),
        "LM Studio (local)": ("http://localhost:1234/v1", False, "openai"),
        "Anthropic": ("https://api.anthropic.com/v1", True, "anthropic"),
    }
    base, key_required, kind = defaults.get(provider, defaults["OpenAI"])
    base_url = cstr(settings.get("base_url") or "").strip().rstrip("/") or base
    return {"provider": provider, "base_url": base_url, "key_required": key_required, "kind": kind}


def _normalize_base_url(base_url):
    base = cstr(base_url or "").strip().rstrip("/")
    for suffix in ("/chat/completions", "/models", "/messages"):
        if base.lower().endswith(suffix):
            base = base[: -len(suffix)].rstrip("/")
    return base


def _extract_error_detail(body):
    if not body:
        return ""
    try:
        data = body if isinstance(body, dict) else json.loads(body)
    except Exception:
        return cstr(body).strip()[:200]
    if isinstance(data, dict):
        err = data.get("error")
        if isinstance(err, dict):
            return cstr(err.get("message") or err.get("type") or "").strip()[:200]
        if isinstance(err, str):
            return err.strip()[:200]
        msg = data.get("message") or data.get("detail")
        if msg:
            return cstr(msg).strip()[:200]
    return ""


def _call_openai_compatible(settings, messages, system_prompt, model):
    cfg = _provider_config(settings)
    base_url = _normalize_base_url(cfg["base_url"])
    if not base_url:
        raise DoubtProviderError("AI provider base URL is not configured.")
    api_key = cstr(settings.get("api_key") or "").strip()
    if cfg["key_required"] and not api_key:
        raise DoubtProviderError("AI API key is not configured.")

    url = base_url + "/chat/completions"
    payload = {
        "model": model,
        "messages": ([{"role": "system", "content": system_prompt}] if system_prompt else []) + messages,
        "temperature": 0.3,
        "max_tokens": 500,
        "frequency_penalty": 0.6,
        "presence_penalty": 0.3,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
    except requests.exceptions.Timeout:
        raise DoubtProviderError("The AI provider did not answer in time.")
    except requests.exceptions.RequestException:
        raise DoubtProviderError("Could not reach the AI provider.")

    if resp.status_code >= 400:
        detail = _extract_error_detail(resp.text)
        if resp.status_code in (401, 403):
            raise DoubtProviderError(detail or "The AI API key was refused.")
        if resp.status_code == 404:
            raise DoubtProviderError(detail or f"AI model or base URL not found (404). URL: {url}")
        if resp.status_code == 429:
            raise DoubtProviderError(detail or "AI rate limit/quota reached. Try again.")
        raise DoubtProviderError(detail or "The AI provider rejected the request.")

    data = resp.json() or {}
    choices = data.get("choices") or []
    if not choices:
        return ""
    msg = (choices[0] or {}).get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        # some providers return list blocks
        content = "".join([c.get("text", "") for c in content if isinstance(c, dict)]).strip()
    content = cstr(content).strip()
    # Some Groq reasoning models may return answer in reasoning when content is empty
    if not content:
        content = cstr(msg.get("reasoning_content") or msg.get("reasoning") or "").strip()
    return content


def _call_anthropic(settings, messages, system_prompt, model):
    cfg = _provider_config(settings)
    base_url = cfg["base_url"] or "https://api.anthropic.com/v1"
    api_key = cstr(settings.get("api_key") or "").strip()
    if not api_key:
        raise DoubtProviderError("AI API key is not configured.")
    url = base_url.rstrip("/") + "/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    # convert messages
    out = []
    for m in messages:
        role = m.get("role") or "user"
        if role not in ("user", "assistant"):
            role = "user"
        out.append({"role": role, "content": cstr(m.get("content") or "")})
    payload = {
        "model": model,
        "max_tokens": 1024,
        "system": system_prompt or "",
        "messages": out,
        "temperature": 0.4,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
    except Exception:
        raise DoubtProviderError("Could not reach the AI provider.")
    if resp.status_code >= 400:
        raise DoubtProviderError("The AI provider rejected the request.")
    data = resp.json() or {}
    parts = data.get("content") or []
    text = []
    for p in parts:
        if isinstance(p, dict) and p.get("type") == "text":
            text.append(cstr(p.get("text") or ""))
    return "\n".join(text).strip()


def _generate_answer(settings, messages, system_prompt):
    model = cstr(settings.get("model") or "").strip()
    if not model:
        # sensible defaults per provider
        provider = cstr(settings.get("provider") or "OpenAI")
        model = {
            "OpenAI": "gpt-4o-mini",
            "Google Gemini": "gemini-1.5-flash",
            "Groq": "llama-3.1-8b-instant",
            "DeepSeek": "deepseek-chat",
            "Anthropic": "claude-3-5-haiku-latest",
            "Ollama (local)": "llama3.1",
            "LM Studio (local)": "local-model",
        }.get(provider, "gpt-4o-mini")

    cfg = _provider_config(settings)
    if cfg["kind"] == "anthropic":
        return _call_anthropic(settings, messages, system_prompt, model)
    return _call_openai_compatible(settings, messages, system_prompt, model)


# -------------------------
# answer building
# -------------------------

def _stored_chunk_rows(scope):
    # Read chunks stored in Doubt Knowledge Chunk (same place embeddings are stored).
    if not frappe.db.exists("DocType", "Doubt Knowledge Chunk"):
        return []
    filters = {}
    std = cstr(scope.get("standard") or "").strip()
    div = cstr(scope.get("division") or "").strip()
    if std:
        filters["standard"] = std
    rows = frappe.get_all(
        "Doubt Knowledge Chunk",
        filters=filters,
        fields=["name", "source", "standard", "division", "source_title", "subject", "topic", "chunk_no", "chunk_text", "embedding_model", "embedding_json"],
        limit_page_length=3000,
    ) or []
    out = []
    for r in rows:
        rdiv = cstr(r.get("division") or "").strip()
        if div and rdiv and rdiv != div:
            continue
        out.append(r)
    return out


def _cosine_similarity(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    try:
        dot = sum(float(x) * float(y) for x, y in zip(a, b))
        na = math.sqrt(sum(float(x) * float(x) for x in a))
        nb = math.sqrt(sum(float(y) * float(y) for y in b))
        if not na or not nb:
            return 0.0
        return dot / (na * nb)
    except Exception:
        return 0.0


def _question_embedding(settings, question):
    model = cstr(settings.get("embedding_model") or "").strip()
    if not model:
        return []
    from frontend_custom_app.api.doubt_provider import get_embeddings
    vecs = get_embeddings(settings, [cstr(question or "")[:2000]], model)
    return vecs[0] if vecs else []


def _build_links(scope, question, sources, settings, has_relevant=True):
    links = []
    seen = set()
    # curated links from matched sources
    for s in sources:
        for key, label in (("youtube_url", "YouTube explanation"), ("reference_url", "Reference link")):
            url = cstr(s.get(key) or "").strip()
            if url and url not in seen:
                seen.add(url)
                links.append({
                    "label": label + (f" - {s.get('title')}" if s.get('title') else ""),
                    "url": url,
                    "kind": "youtube" if key == "youtube_url" else "reference",
                })
    # fallback youtube search link only when no relevant notes/links found
    if not links and not has_relevant and _safe_int(settings.get("default_youtube_search"), 1):
        q = cstr(question or "").strip()
        std = cstr(scope.get("standard") or "").strip()
        parts = []
        if std:
            parts.append(f"class {std}")
        parts.append(q)
        parts.append("explanation")
        query = " ".join([p for p in parts if p]).strip()
        if query:
            url = "https://www.youtube.com/results?search_query=" + requests.utils.quote(query)
            if url not in seen:
                links.append({
                    "label": f"Find a video: {query[:55]}" + ("..." if len(query) > 55 else ""),
                    "url": url,
                    "kind": "youtube_search",
                })
    return links[:4]


def _clean_answer(text, max_chars=1800):
    text = _clean(text)
    if not text:
        return ""

    # Normalize line breaks
    raw_lines = [l.rstrip() for l in text.replace('\r\n', '\n').replace('\r', '\n').split('\n')]
    # Collapse excessive blank lines
    lines = []
    blank = False
    for l in raw_lines:
        s = l.strip()
        if not s:
            if not blank:
                lines.append('')
            blank = True
        else:
            lines.append(s)
            blank = False
    text = '\n'.join(lines).strip()

    # Remove repeated paragraphs/blocks
    parts = [p.strip() for p in re.split(r'\n{2,}', text) if p.strip()]
    out = []
    seen = set()
    for p in parts:
        norm = re.sub(r'[^a-z0-9\u0900-\u0D7F]+', ' ', p.lower()).strip()
        norm = re.sub(r'\s+', ' ', norm)
        if len(norm) < 25:
            out.append(p)
            continue
        # exact/near duplicate block
        if norm in seen:
            continue
        # also catch near-duplicates by prefix
        prefix = norm[:120]
        if any(prefix == s[:120] for s in seen if len(s) > 80 and len(prefix) > 80):
            continue
        seen.add(norm)
        out.append(p)
    text = '\n\n'.join(out).strip()

    # Remove repeated lines/sentences while preserving order
    lines = [l.strip() for l in text.split('\n')]
    deduped = []
    seen_lines = set()
    repeat_streak = 0
    for l in lines:
        if not l:
            if deduped and deduped[-1] != '':
                deduped.append('')
            repeat_streak = 0
            continue
        norm = re.sub(r'[^a-z0-9\u0900-\u0D7F]+', ' ', l.lower()).strip()
        norm = re.sub(r'\s+', ' ', norm)
        is_bullet = bool(re.match(r'^([-*•]|\d+[\).])\s+', l))
        if len(norm) > 35 and norm in seen_lines:
            repeat_streak += 1
            # once repetition starts, stop (model is looping)
            if repeat_streak >= 1:
                break
            continue
        if len(norm) > 35:
            seen_lines.add(norm)
        # also detect sentence-level loop inside a line
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', l) if s.strip()]
        if len(sentences) > 2:
            seen_s = set()
            new_s = []
            for s in sentences:
                sn = re.sub(r'[^a-z0-9\u0900-\u0D7F]+', ' ', s.lower()).strip()
                sn = re.sub(r'\s+', ' ', sn)
                if len(sn) > 30 and sn in seen_s:
                    continue
                if len(sn) > 30:
                    seen_s.add(sn)
                new_s.append(s)
            l = ' '.join(new_s).strip()
        deduped.append(l)
        repeat_streak = 0

    text = '\n'.join(deduped).strip()
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Hard cap by chars with sentence boundary
    if len(text) > max_chars:
        cut = text[:max_chars]
        m = re.search(r'.*[.!?](?=\s|$)', cut, flags=re.S)
        text = (m.group(0).strip() if m else cut.strip())
    return text.strip()



def _is_study_question(question):
    q = _clean(question).lower().strip()
    if not q:
        return False
    greetings = {
        "hi", "hii", "hiii", "hello", "hey", "yo", "ok", "okay", "thanks", "thank you",
        "good morning", "good afternoon", "good evening", "good night", "namaste",
        "bye", "yes", "no", "hmm", "hlo", "helo", "hola"
    }
    compact = re.sub(r"[^a-z0-9\u0900-\u0D7F\s]+", "", q).strip()
    if compact in greetings:
        return False
    toks = _tokens(q)
    if not toks:
        return False
    # very short/noise input like "hi", "test"
    if len(compact) <= 4 and len(toks) <= 1:
        return False
    return True

def _system_prompt(settings, scope, language, has_notes, question=''):
    base = cstr(settings.get("system_prompt") or "").strip() or (
        "You are a friendly school tutor for children. Explain clearly and simply for the student's class level. "
        "Use ONLY the provided class notes/context as the main source. "
        "If the notes do not contain the answer, say clearly that it was not found in the class notes and ask the student to check the chapter name/page or ask the teacher. "
        "Do not guess chapter names/topics. Never answer outside the student's standard/syllabus."
    )
    std = cstr(scope.get("standard") or "N/A")
    div = cstr(scope.get("division") or "")
    prog = cstr(scope.get("program") or "")
    scope_line = f"Student class scope: Standard={std}" + (f", Section/Division={div}" if div else "") + (f", Program={prog}" if prog else "") + "."
    lang_line = f"Reply in language code '{language}'. If it is not English, answer fully in that language (keep technical terms simple)."
    if has_notes:
        notes_line = "Relevant class notes/context are provided below. Base your answer only on them. If the question asks for a chapter name/topic and it is not clearly present in notes, say you could not find it in the provided notes."
    else:
        notes_line = "No relevant class notes were found for this question. Do NOT guess. Tell the student the exact chapter/topic was not found in the uploaded class notes for their class, and suggest what to ask (chapter name/number/page)."
    q = cstr(question).lower()
    is_name_q = any(k in q for k in ["chapter name", "name of chapter", "topic name", "title of chapter", "what is chapter", "which chapter"])
    format_line = (
        "Format the answer professionally and clearly. Do NOT repeat any point.\n"
        "Use exactly this structure:\n"
        "**Simple answer**\n(1-3 short sentences)\n\n"
        "**Key points**\n- 2 to 4 bullets\n\n"
        "**Easy example**\n(1 small example, or 'Not needed for this question.')\n\n"
        "**Try this**\n(1 short practice question)\n\n"
        "Rules: keep it under 140 words, no repeated sentences, no filler, no teacher-training text, no curriculum codes."
    )
    if is_name_q:
        format_line = (
            "The student asked for a chapter/topic name. Be precise.\n"
            "Use this structure:\n"
            "**Simple answer**\n(State the chapter/topic name only if it is clearly found in notes; otherwise say not found in notes.)\n\n"
            "**Key points**\n- 1 to 3 short bullets with only relevant evidence from notes\n\n"
            "**Try this**\n(Ask the student to share chapter number/page for exact answer)\n\n"
            "No guessing. No repetition. Under 90 words."
        )
    return base + "\n\n" + scope_line + "\n" + lang_line + "\n" + notes_line + "\n\n" + format_line


@frappe.whitelist()
def get_doubt_context():
    student = _require_student()
    scope = _student_scope(student.name)
    settings = _get_settings()
    scope["enabled"] = bool(_safe_int(settings.get("enabled"), 1))
    scope["language"] = _language()
    return scope


@frappe.whitelist()
def get_history(limit=20):
    student = _require_student()
    limit = max(1, min(_safe_int(limit, 20), 50))
    rows = frappe.get_all(
        "Doubt Chat Message",
        filters={"student": student.name, "user": frappe.session.user},
        fields=["name", "question", "answer", "standard", "division", "sources_json", "links_json", "attachment", "creation", "language"],
        order_by="creation desc",
        limit_page_length=limit,
    )
    out = []
    for r in rows:
        out.append({
            "name": r.name,
            "question": cstr(r.get("question") or ""),
            "answer": cstr(r.get("answer") or ""),
            "standard": cstr(r.get("standard") or ""),
            "division": cstr(r.get("division") or ""),
            "sources": _json_loads(r.get("sources_json"), []),
            "links": _json_loads(r.get("links_json"), []),
            "attachment": cstr(r.get("attachment") or ""),
            "creation": cstr(r.get("creation") or ""),
        })
    out.reverse()
    # include attachment if field exists
    return out


@frappe.whitelist()
def rebuild_knowledge_index():
    frappe.only_for(("System Manager", "Education Manager"))
    from frontend_custom_app.api import doubt_index
    return doubt_index.rebuild_all()


@frappe.whitelist(methods=["POST"])
def clear_history():
    student = _require_student()
    names = frappe.get_all("Doubt Chat Message", filters={"student": student.name, "user": frappe.session.user}, pluck="name")
    if names:
        frappe.db.delete("Doubt Chat Message", {"name": ["in", names]})
        frappe.db.commit()
    return {"ok": True, "deleted": len(names)}


@frappe.whitelist(methods=["POST"])
def ask_doubt(question=None, language=None, mode=None, attachment=None):
    student = _require_student()
    question = _clean(question)
    attachment = cstr(attachment or "").strip()
    if not question:
        frappe.throw("Please enter your doubt/question.")
    if len(question) > 2000:
        question = question[:2000]

    scope = _student_scope(student.name)
    settings = _get_settings()
    if not _safe_int(settings.get("enabled"), 1):
        frappe.throw("Ask a Doubt is currently disabled. Please contact your teacher.")

    lang = cstr(language or "").strip() or _language() or "en"

    # Friendly response for greetings/small talk/basic assistant questions
    if not attachment:
        qclean = _clean(question).lower().strip()
        compact = re.sub(r"[^a-z0-9\u0900-\u0D7F\s]+", "", qclean).strip()
        greetings = {"hi", "hii", "hiii", "hello", "hey", "yo", "hlo", "helo", "hola", "namaste",
                     "good morning", "good afternoon", "good evening", "good night"}
        thanks = {"thanks", "thank you", "thankyou", "thx", "ok thanks", "okay thanks"}
        identity = {"who are you", "what are you", "are you a bot", "are you ai", "are you real"}
        capability = {
            "what can you do", "what can you do for me", "how can you help", "how can you help me",
            "help", "what do you do", "how does this work", "what is this"
        }
        smalltalk_answer = None
        if compact in greetings:
            smalltalk_answer = (
                "**Answer**\n"
                "Hello! I'm Study Buddy, your class learning assistant.\n\n"
                "**I can help you with**\n"
                "- Explaining topics from your class notes in simple words.\n"
                "- Giving examples and step-by-step answers.\n"
                "- Creating practice questions from your lesson.\n\n"
                "Ask any doubt from your syllabus to get started."
            )
        elif compact in thanks:
            smalltalk_answer = (
                "**Answer**\n"
                "You're welcome. If you have another doubt from your class notes, I'm here to help."
            )
        elif compact in identity:
            smalltalk_answer = (
                "**Answer**\n"
                "I'm Study Buddy, an AI learning assistant for your class.\n\n"
                "**How I help**\n"
                "- I answer doubts using the notes and books uploaded for your class.\n"
                "- I explain concepts in simple, step-by-step language.\n"
                "- If something is not in your class notes, I'll tell you clearly instead of guessing."
            )
        elif compact in capability:
            smalltalk_answer = (
                "**Answer**\n"
                "I can help you understand your class subjects using the notes provided by your school.\n\n"
                "**You can ask me to**\n"
                "- Explain a chapter or topic in simple words.\n"
                "- Give an easy example.\n"
                "- Solve a doubt step by step.\n"
                "- Give practice questions with answers."
            )
        elif not _is_study_question(question):
            smalltalk_answer = (
                "**Answer**\n"
                "I can help with study doubts from your class notes.\n\n"
                "**Try asking**\n"
                "- Explain a topic from your chapter in simple words.\n"
                "- Give an example for a concept you did not understand.\n"
                "- Ask for practice questions from your lesson."
            )
        if smalltalk_answer:
            return {
                "name": None,
                "answer": smalltalk_answer,
                "sources": [],
                "links": [],
                "scope": {
                    "standard": scope.get("standard") or "",
                    "division": scope.get("division") or "",
                    "program": scope.get("program") or "",
                },
                "used_notes": False,
                "matched": False,
                "source_count": 0,
            }

    max_chars = max(2000, min(_safe_int(settings.get("max_context_chars"), 12000), 24000))

    # Prefer stored chunks (and embeddings when configured); fall back to live text if index empty.
    stored = _stored_chunk_rows(scope)
    if stored and not _safe_int(settings.get("use_stored_chunks"), 1):
        stored = []
    if stored:
        scored = []
        q_emb = _question_embedding(settings, question)
        for row in stored:
            chunk = cstr(row.get("chunk_text") or "").strip()
            if not chunk:
                continue
            text_score = _score_chunk(chunk, _tokens(question), question)
            emb_score = 0.0
            if q_emb and row.get("embedding_json"):
                try:
                    emb_score = _cosine_similarity(q_emb, json.loads(row.get("embedding_json") or "[]")) * 8.0
                except Exception:
                    emb_score = 0.0
            sc = max(text_score, emb_score)
            if text_score > 0:
                sc += text_score * 0.25
            scored.append({"score": sc, "text": chunk, "row": row})
        for ch in _find_chapter_chunks(question, "\n".join(cstr(r.get("chunk_text") or "") for r in stored)):
            scored.append({"score": 8.0, "text": ch, "row": stored[0]})
        scored.sort(key=lambda x: x["score"], reverse=True)
        meaningful = [x for x in scored if x["score"] >= 1.2]
        if not meaningful:
            meaningful = scored[:2]
        top = meaningful[:6]
        parts = []
        used_sources = []
        seen = set()
        total = 0
        for item in top:
            t = cstr(item["text"]).strip()
            if total + len(t) > max_chars:
                t = t[: max(0, max_chars - total)]
            row = item["row"]
            label = cstr(row.get("source_title") or row.get("subject") or row.get("source") or "Class note")
            topic = cstr(row.get("topic") or "")
            parts.append(f"[Source: {label}{(' | Topic: ' + topic) if topic else ''}]\n{t}")
            total += len(t)
            sid = cstr(row.get("source") or "")
            if sid and sid not in seen:
                seen.add(sid)
                used_sources.append({
                    "name": sid,
                    "title": cstr(row.get("source_title") or ""),
                    "subject": cstr(row.get("subject") or ""),
                    "topic": cstr(row.get("topic") or ""),
                    "score": round(float(item.get("score") or 0), 2),
                })
            if total >= max_chars:
                break
        context = "\n\n---\n\n".join(parts)
        has_relevant = any((x.get("score") or 0) >= 1.2 for x in top)
        source_count = len(set(cstr(r.get("source") or "") for r in stored))
    else:
        context, used_sources, source_count, has_relevant = _retrieve_context(scope, question, max_chars=max_chars)

    has_notes = bool(context.strip()) and has_relevant

    system_prompt = _system_prompt(settings, scope, lang, has_notes, question)

    # include recent short history for follow-ups (same student, same standard)
    history = frappe.get_all(
        "Doubt Chat Message",
        filters={"student": student.name, "user": frappe.session.user, "standard": scope.get("standard") or ""},
        fields=["question", "answer"],
        order_by="creation desc",
        limit_page_length=4,
    )
    history.reverse()

    messages = []
    for h in history:
        q = cstr(h.get("question") or "").strip()
        a = cstr(h.get("answer") or "").strip()
        if q:
            messages.append({"role": "user", "content": q})
        if a:
            messages.append({"role": "assistant", "content": a[:1500]})

    attachment_note = ""
    if attachment:
        # we don't OCR image here; we store and acknowledge it
        attachment_note = f"\n\nStudent attached an image/file: {attachment}. If the question depends on it, ask them to type the exact question from the image."

    user_content = question
    if context:
        user_content = (
            "Class notes/context (use this first):\n" + context
            + "\n\nStudent doubt/question:\n" + question + attachment_note
        )
    else:
        user_content = (
            "No relevant class notes found for this question in this class.\n\nStudent doubt/question:\n" + question + attachment_note
        )

    # mode hint (explain simpler / example)
    mode = cstr(mode or "").strip().lower()
    if mode == "simpler":
        user_content += "\n\nPlease explain in a very simple way for this class level."
    elif mode == "example":
        user_content += "\n\nPlease give an easy example."
    elif mode == "steps":
        user_content += "\n\nPlease explain step by step."

    messages.append({"role": "user", "content": user_content})

    # If no relevant class notes matched, avoid hallucinated answers.
    if not has_notes:
        std = cstr(scope.get("standard") or "your class")
        answer = (
            "**Simple answer**\n"
            f"I could not find this exact topic in the uploaded class notes for {std}. I don’t want to guess the wrong answer.\n\n"
            "**Key points**\n"
            "- Please check the chapter name/number or page from your book.\n"
            "- Ask your teacher to upload the chapter notes/book for this topic.\n"
            "- You can also type the question with the chapter name for a better answer.\n\n"
            "**Try this**\n"
            "Can you share the chapter number and chapter name from your book?"
        )
    else:
        try:
            answer = _generate_answer(settings, messages, system_prompt)
        except DoubtProviderError as e:
            frappe.throw(cstr(e))

        answer = _clean_answer(answer) or "I could not generate an answer right now. Please try again."

    links = _build_links(scope, question, used_sources, settings, has_relevant=has_relevant)

    # save chat
    try:
        payload = {
            "doctype": "Doubt Chat Message",
            "student": student.name,
            "user": frappe.session.user,
            "standard": scope.get("standard") or "",
            "division": scope.get("division") or "",
            "question": question,
            "answer": answer,
            "sources_json": json.dumps(used_sources, ensure_ascii=False),
            "links_json": json.dumps(links, ensure_ascii=False),
            "language": lang,
        }
        if attachment:
            payload["attachment"] = attachment
        doc = frappe.get_doc(payload)
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        msg_name = doc.name
    except Exception:
        frappe.log_error(frappe.get_traceback(), "Ask Doubt save failed")
        msg_name = None

    return {
        "name": msg_name,
        "answer": answer,
        "sources": used_sources,
        "links": links,
        "scope": {
            "standard": scope.get("standard") or "",
            "division": scope.get("division") or "",
            "program": scope.get("program") or "",
        },
        "used_notes": has_notes,
        "matched": has_relevant,
        "source_count": source_count,
    }


def _settings_for_test(doc=None):
    # use current saved settings; allow unsaved form values passed from client
    settings = _get_settings()
    if isinstance(doc, str):
        try:
            doc = json.loads(doc)
        except Exception:
            doc = None
    if isinstance(doc, dict):
        for k in (
            "provider", "model", "api_key", "base_url",
            "embedding_provider", "embedding_model", "embedding_api_key", "embedding_base_url",
            "chunk_size",
        ):
            if k in doc and cstr(doc.get(k)).strip():
                settings[k] = cstr(doc.get(k)).strip()
    return settings


@frappe.whitelist()
def test_connection(doc=None):
    frappe.only_for(("System Manager", "Education Manager"))
    from frontend_custom_app.api import doubt_provider
    settings = _settings_for_test(doc)
    return doubt_provider.test_connection(settings)


@frappe.whitelist()
def fetch_models(doc=None):
    frappe.only_for(("System Manager", "Education Manager"))
    from frontend_custom_app.api import doubt_provider
    settings = _settings_for_test(doc)
    return doubt_provider.fetch_models(settings)


@frappe.whitelist()
def test_embedding_connection(doc=None):
    frappe.only_for(("System Manager", "Education Manager"))
    from frontend_custom_app.api import doubt_provider
    settings = _settings_for_test(doc)
    return doubt_provider.test_embedding_connection(settings)
