import json

from asyncio import StreamReader, StreamWriter
from os import environ
from collections import defaultdict

from .llm_handler import send_to_llm

cache = defaultdict(list)

async def handle_message(writer, number, message, timestamp, contact='не задано'):
    print(f'Новое сообщение!\nТелеофон: {number}\nСообщение: {message}\nВремя: {timestamp}\nИмя: {contact}\n')
    answer = {'type': 'send', 'phone': number, 'message': '{}'}
    if message.startswith('$clean'):
        del cache[number]
        print(f'Кэш у {number} очищен\n')
    text = f'Используется модель {environ.get('MODEL_NAME')}. Ожидаю ответа...'
    answer['message'] = text
    data = json.dumps(answer) + '\n'
    writer.write(data.encode())
    await writer.drain()
    print(f'\nЗапрос отправлено к ллм от {number}:{contact}\n', data)
    response = await send_to_llm(message, cache[number], contact)
    print(f'\nПришел ответ от ллм для {number}:{contact}:', response)
    cache[number].append(message)
    cache[number].append(response)
    answer['message'] = response
    data = json.dumps(answer) + '\n'
    writer.write(data.encode())
    await writer.drain()

async def handler(reader: StreamReader, writer: StreamWriter):
    try:
        while True:
            data = await reader.readline()
            if not data:
                break

            message = data.decode()
            content = str()
            try:
                content = json.loads(message)
            except Exception as e:
                print('Ошибка JSON', e)
            match content:
                case {'type': 'client', 'platform': platorm, 'device': device}:
                    print(f'Новое соедение!\nПлатформа: {platorm}\nИмя устройства: {device}\n')
                case {'type': 'sms', 'phone': number, 'message': message, 'timestamp': timestamp, 'contact': contact}:
                    await handle_message(writer, number, message, timestamp, contact)
                case {'type': 'sms', 'phone': number, 'message': message, 'timestamp': timestamp}:
                    await handle_message(writer, number, message, timestamp)
                case {'type': 'sent', 'phone': phone, 'status': status}:
                    print(f'Статус отправки сообщения на номер:{phone} - {status}')
                case _:
                    print('Ошибка сообщения, недопустимый формат')
    finally:  
        writer.close()
        await writer.wait_closed()

