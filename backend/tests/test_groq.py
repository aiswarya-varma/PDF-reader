import asyncio
from app.services.llm_service import generate_answer


async def main():
    answer = await generate_answer(
        "How to let models manage their own context?"
    )

    print(answer)


asyncio.run(main())