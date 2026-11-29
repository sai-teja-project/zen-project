"""The suite itself must be unable to reach the network."""
import asyncio
import socket

import pytest

pytestmark = pytest.mark.expects_network_block


def test_socket_and_dns_blocked():
    with pytest.raises(RuntimeError, match="blocked"):
        socket.create_connection(("127.0.0.1", 9), timeout=1)
    with pytest.raises(RuntimeError, match="blocked"):
        socket.getaddrinfo("example.com", 443)
    with socket.socket() as s, pytest.raises(RuntimeError, match="blocked"):
        s.connect(("127.0.0.1", 9))


def test_httpx_blocked():
    import httpx

    async def go():
        async with httpx.AsyncClient(timeout=2) as c:
            await c.get("http://127.0.0.1:9/")
    with pytest.raises(Exception):
        asyncio.run(go())


def test_provider_post_blocked():
    from zen.providers.adapters import _post
    with pytest.raises(Exception):
        asyncio.run(_post("http://127.0.0.1:9/x", {}, {}, 2))
