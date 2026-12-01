import asyncio

async def fetch_data():
    await asyncio.sleep(1)
    return {"data": 123}


async def process():
    data = fetch_data()
    print(data["data"])


def main():
    process()


main()