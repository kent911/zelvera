# Copyright (c) 2026 Chernomurov Egor Mikhailovich. All rights reserved.
import httpx

from app.services import i18n, net, settings_store

from .llm import LLMError, _keep_alive


async def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    backend = settings_store.embed_backend()
    if backend in ("openai", "lmstudio"):
        return await _embed_openai(texts)
    return await _embed_ollama(texts)


async def _embed_openai(texts: list[str]) -> list[list[float]]:
    base_url = settings_store.embed_base_url()
    model = settings_store.get("embed_model")
    url = f"{base_url}/embeddings"
    headers = {"Authorization": f"Bearer {settings_store.embed_api_key()}"}
    payload = {"model": model, "input": texts}
    async with net.async_client(url, timeout=180) as client:
        try:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPError as exc:
            raise LLMError(
                i18n.t("llm.openai_api_error", err=exc)
            ) from exc
    items = data.get("data") or []
    embeddings = [item.get("embedding") for item in items if item.get("embedding")]
    if not embeddings:
        raise LLMError(i18n.t("embeddings.empty"))
    return embeddings


async def _embed_ollama(texts: list[str]) -> list[list[float]]:
    base_url = settings_store.get("ollama_base_url")
    model = settings_store.get("embed_model")
    url = f"{base_url}/api/embed"
    payload = {
        "model": model,
        "input": texts,
        "keep_alive": await _keep_alive(),
    }
    async with net.async_client(url, timeout=180) as client:
        try:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPError as exc:
            raise LLMError(
                i18n.t("llm.ollama_connect_failed", url=url, err=exc)
            ) from exc
    embeddings = data.get("embeddings")
    if not embeddings:
        raise LLMError(i18n.t("embeddings.empty"))
    return embeddings
