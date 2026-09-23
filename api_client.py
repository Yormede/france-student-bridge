from config.config import API_BASE_URL, REQUEST_TIMEOUT, SSE_TIMEOUT
from sse_parser import parse_sse_stream, parse_sse_stream_sync


class FranceStudentAPI:
    def __init__(self, auth):
        self._auth = auth

    def _headers(self, extra=None):
        headers = self._auth.get_headers()
        if extra:
            headers.update(extra)
        return headers

    def _chat_create_body(self, message, agent_id, images, files,
                          enable_web_search):
        return {
            "agentId": agent_id,
            "initialContent": message,
            "images": images or [],
            "files": files or [],
            "enableWebSearch": enable_web_search,
            "isIncognito": False,
            "isPrivate": True,
        }

    async def _get(self, session, path, **kwargs):
        headers = kwargs.pop("headers", None)
        return await session.get(
            f"{API_BASE_URL}{path}",
            headers=self._headers(headers),
            **kwargs,
        )

    async def _post(self, session, path, json=None, **kwargs):
        headers = kwargs.pop("headers", None)
        return await session.post(
            f"{API_BASE_URL}{path}",
            headers=self._headers(headers),
            json=json,
            **kwargs,
        )

    async def _delete(self, session, path, **kwargs):
        headers = kwargs.pop("headers", None)
        return await session.delete(
            f"{API_BASE_URL}{path}",
            headers=self._headers(headers),
            **kwargs,
        )

    async def get_models(self, include_disabled=False):
        import httpx
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await self._get(
                c,
                "/chats/agents",
                params={"include-disabled": str(include_disabled).lower()},
            )
            r.raise_for_status()
            agents = r.json()
            return [
                {
                    "id": a["id"],
                    "name": a["name"],
                    "namespace": a.get("namespace"),
                    "description": a.get("description", ""),
                    "model": a.get("model", ""),
                    "modelProvider": a.get("modelProvider", ""),
                    "isActive": a.get("isActive", False),
                    "isDefault": a.get("isDefault", False),
                }
                for a in agents
                if include_disabled or a.get("isActive")
            ]

    async def create_chat(self, message, agent_id=None, images=None, files=None,
                          enable_web_search=False):
        import httpx
        body = self._chat_create_body(
            message,
            agent_id,
            images,
            files,
            enable_web_search,
        )
        async with httpx.AsyncClient(timeout=SSE_TIMEOUT) as c:
            for path in ("/chats/stream", "/chats"):
                async with c.stream(
                    "POST",
                    f"{API_BASE_URL}{path}",
                    headers=self._headers(),
                    json=body,
                ) as r:
                    if path == "/chats/stream" and r.status_code in (404, 405):
                        continue
                    r.raise_for_status()
                    events = []
                    async for ev in parse_sse_stream(r):
                        events.append(ev)
                    return events
        raise RuntimeError("No supported France Student create-chat endpoint")

    def stream_chat(self, message, agent_id=None, images=None, files=None,
                    enable_web_search=False):
        import httpx
        body = self._chat_create_body(
            message,
            agent_id,
            images,
            files,
            enable_web_search,
        )
        with httpx.Client(timeout=SSE_TIMEOUT) as client:
            for path in ("/chats/stream", "/chats"):
                with client.stream(
                    "POST",
                    f"{API_BASE_URL}{path}",
                    headers=self._headers(),
                    json=body,
                ) as response:
                    if path == "/chats/stream" and response.status_code in (404, 405):
                        continue
                    response.raise_for_status()
                    yield from parse_sse_stream_sync(response)
                    return
        raise RuntimeError("No supported France Student create-chat endpoint")

    async def send_message(self, chat_id, message, agent_id=None, images=None,
                           files=None, enable_web_search=False):
        import httpx
        body = {
            "content": message,
            "images": images or [],
            "files": files or [],
            "enableWebSearch": enable_web_search,
        }
        if agent_id is not None:
            body["agentId"] = agent_id
        async with httpx.AsyncClient(timeout=SSE_TIMEOUT) as c:
            async with c.stream(
                "POST",
                f"{API_BASE_URL}/chats/{chat_id}",
                headers=self._headers(),
                json=body,
            ) as r:
                r.raise_for_status()
                events = []
                async for ev in parse_sse_stream(r):
                    events.append(ev)
                return events

    async def reconnect_stream(self, chat_id, last_event_id):
        import httpx
        headers = {
            **self._headers(),
            "Last-Event-ID": str(last_event_id),
        }
        async with httpx.AsyncClient(timeout=SSE_TIMEOUT) as c:
            async with c.stream(
                "GET",
                f"{API_BASE_URL}/chats/{chat_id}/stream",
                headers=headers,
                params={"last_event_id": last_event_id},
            ) as r:
                r.raise_for_status()
                events = []
                async for ev in parse_sse_stream(r):
                    events.append(ev)
                return events

    async def get_chat(self, chat_id):
        import httpx
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.get(
                f"{API_BASE_URL}/chats/{chat_id}",
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    async def get_chats(self, limit=20, cursor_chat_id=None):
        import httpx
        params = {"limit": limit}
        if cursor_chat_id:
            params["cursor_chat_id"] = cursor_chat_id
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.get(
                f"{API_BASE_URL}/chats",
                headers=self._headers(),
                params=params,
            )
            r.raise_for_status()
            return r.json()

    async def delete_chat(self, chat_id):
        import httpx
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.delete(
                f"{API_BASE_URL}/chats/{chat_id}",
                headers=self._headers(),
            )
            r.raise_for_status()

    async def get_chat_usage(self, chat_id):
        import httpx
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.get(
                f"{API_BASE_URL}/chats/{chat_id}/usage",
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    async def upload_file(self, file_path):
        from pathlib import Path
        file_path = Path(file_path)
        content_type = _guess_content_type(file_path.name)
        return await self.upload_bytes(
            file_path.name,
            file_path.read_bytes(),
            content_type,
        )

    async def upload_bytes(self, filename, content,
                           content_type="application/octet-stream"):
        import httpx
        auth_header = self._auth.get_headers().get("Authorization")
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.post(
                f"{API_BASE_URL}/files/upload",
                headers={"Authorization": auth_header},
                files={"file": (filename, content, content_type)},
            )
            r.raise_for_status()
            return r.json()

    async def get_image(self, chat_id, message_id, image_id):
        import httpx
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as c:
            r = await c.get(
                f"{API_BASE_URL}/chats/{chat_id}/messages/{message_id}/images/{image_id}",
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.content, r.headers.get("content-type", "image/png")


def _guess_content_type(filename):
    from pathlib import Path
    suffix = Path(filename).suffix.lower()
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
        ".svg": "image/svg+xml",
        ".pdf": "application/pdf",
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".json": "application/json",
    }.get(suffix, "application/octet-stream")
