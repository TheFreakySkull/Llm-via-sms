import asyncio
from os import environ
from tcp_handler.tcp_handler import handler
from dotenv import load_dotenv

load_dotenv()

async def main():
    print('TCP Сервер будет запущен на', f"{environ.get('HOST')}:{environ.get('PORT')}")
    print('Конфигурацию можно изменить в config.py')
    server = await asyncio.start_server(handler, environ.get('HOST'), environ.get('PORT'))
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    asyncio.run(main())
