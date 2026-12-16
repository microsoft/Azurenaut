import asyncio
import os

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types.a2a_pb2 import Role, SendMessageRequest
from azure.identity.aio import ManagedIdentityCredential


async def main():
    async with ManagedIdentityCredential(client_id=os.environ["A2A_MI_CLIENT_ID"]) as cred:
        access = await cred.get_token("https://ai.azure.com/.default")
        async with httpx.AsyncClient(
            headers={"Authorization": f"Bearer {access.token}", "A2A-Version": "1.0"},
            timeout=httpx.Timeout(120.0),
        ) as http:
            resolver = A2ACardResolver(
                httpx_client=http,
                base_url=os.environ["A2A_URL"],
                agent_card_path="agentCard/v1.0",
            )
            card = await resolver.get_agent_card()
            client = await create_client(
                agent=card, client_config=ClientConfig(streaming=False, httpx_client=http)
            )
            try:
                message = new_text_message(os.environ["A2A_LEAF"], role=Role.ROLE_USER)
                async for result in client.send_message(SendMessageRequest(message=message)):
                    print(result)  # Synthetic data only; never print access.token.
            finally:
                await client.close()


if __name__ == "__main__":
    asyncio.run(main())
