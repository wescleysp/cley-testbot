from dotenv import load_dotenv
import discord
import os
import re
from groq import Groq

load_dotenv()

# Configurar Groq
groq = Groq(api_key=os.getenv('GROQ_API_KEY'))
MODEL = 'llama-3.3-70b-versatile'
SYSTEM_PROMPT = "Responda em portugues brasileiro. Seja breve, maximo duas frases."

# Set up intents
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f'Bot conectado como {client.user}')
    print(f'Servidores: {[g.name for g in client.guilds]}')
    print('Aguardando mensagens...')


def perguntar(prompt):
    response = groq.chat.completions.create(
        model=MODEL,
        messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': prompt},
        ],
    )
    return response.choices[0].message.content


@client.event
async def on_message(message):
    if message.author == client.user:
        return

    content = message.content.strip()

    # Comando $pergunta: texto
    if content.lower().startswith('$pergunta:'):
        pergunta = content[len('$pergunta:'):].strip()
        if not pergunta:
            await message.channel.send('Escreva sua pergunta depois de `$pergunta:`')
            return

        print(f'[PERGUNTA] {message.author}: {pergunta}')

        async with message.channel.typing():
            try:
                resposta = perguntar(pergunta)

                if len(resposta) > 2000:
                    partes = [resposta[i:i+1990] for i in range(0, len(resposta), 1990)]
                    for parte in partes:
                        await message.channel.send(parte)
                else:
                    await message.channel.send(resposta)

                print(f'[RESPOSTA] {resposta[:100]}...')
            except Exception as e:
                print(f'[ERRO] {e}')
                await message.channel.send('Erro ao processar sua pergunta.')

    # Detectar links e comentar
    urls = re.findall(r'https?://\S+', content)
    if urls and not content.lower().startswith('$'):
        print(f'[LINK] {message.author}: {urls}')

        async with message.channel.typing():
            try:
                prompt = f"Comente brevemente sobre estes links: {', '.join(urls)}"
                resposta = perguntar(prompt)
                await message.channel.send(resposta)
                print(f'[COMENTARIO LINK] {resposta[:100]}...')
            except Exception as e:
                print(f'[ERRO] {e}')


client.run(os.getenv('DISCORD_TOKEN'))
