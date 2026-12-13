import asyncio
import os
import sys
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled
from agents.mcp import MCPServerStdio, create_static_tool_filter

set_tracing_disabled(disabled=True)

client = AsyncOpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

model = OpenAIChatCompletionsModel(
    model="openai/gpt-oss-20b",
    openai_client=client,
)

mcp_params = {"command": "uvx", "args": ["chuk-mcp-open-meteo"]}
weather_filter = create_static_tool_filter(
    allowed_tool_names=["geocode_location", "get_weather_forecast"]
)

async def main():
    question = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Prognoza meteo azi în București?"

    async with MCPServerStdio(params=mcp_params, tool_filter=weather_filter) as mcp_server:
        weather_agent = Agent(
            name="WeatherAssistant",
            instructions=(
                "Folosește uneltele meteo pentru date reale. Răspunde STRICT în formatul de mai jos, "
                "fără fraze introductive sau concluzii narative:\n"
                "- **Oraș / Data:** ...\n"
                "- **Temperatură curentă:** ... °C\n"
                "- **Maximă / Minimă:** ... °C / ... °C\n"
                "- **Cer:** (alege doar dintre: senin, parțial noros, noros, ceață, ploaie, ninsoare)\n"
                "- **Vânt:** ... km/h\n"
                "- **Precipitații:** ... mm"
            ),
            model=model,
            mcp_servers=[mcp_server],
        )

        result = await Runner.run(weather_agent, question)
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
