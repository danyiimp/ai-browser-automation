import asyncio

from app.core.agent import create_agent
from app.services.playwright_service import PlaywrightMCPClient
from app.ui.cli import run_cli


async def main():
    async with PlaywrightMCPClient() as client:
        agent_executor = await create_agent(client)
        await run_cli(agent_executor)


if __name__ == "__main__":
    asyncio.run(main())
