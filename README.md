# weather-mcp-agent

A small AI agent that answers weather questions. The language model decides on its own when to call weather tools exposed by an existing MCP server, then writes the answer in a fixed format.

## What it uses

- OpenAI Agents SDK (version 0.27.0): defines the agent and runs the tool-calling loop.
- openai/gpt-oss-20b, an open-weight model, hosted by Groq (free plan, OpenAI-compatible API).
- chuk-mcp-open-meteo: an existing MCP weather server (Open-Meteo data), started locally with uvx. I did not write this server.
- Docker to run the app. GitHub Actions builds the image on every push to main.

## How it works

1. The question is given on the command line.
2. agent.py starts the MCP server as a local process (stdio).
3. Only two of the server tools are exposed to the model: geocode_location and get_weather_forecast.
4. The model chooses which tool to call and with what arguments.
5. The model writes the final answer in the fixed format set in the agent instructions (in Romanian).

## Run

Requirements: Docker and a Groq API key in the GROQ_API_KEY environment variable. The key is never stored in the image or in the repository.

Build the image:

    docker build -t weather-mcp-agent .

Set the key in the current shell session (the input is hidden):

    read -rs GROQ_API_KEY
    export GROQ_API_KEY

Run with a question (without a question, this one is the default):

    docker run --rm -e GROQ_API_KEY weather-mcp-agent "Prognoza meteo azi în București?"

## Example output

This is the output I got when I ran it, on 2026-12-13. I did not compare the values with another weather source.

    **Oraș / Data:** București / 2026-12-13
    **Temperatură curentă:** 2.5 °C
    **Maximă / Minimă:** 4.5 °C / -2.9 °C
    **Cer:** senin
    **Vânt:** 6.3 km/h
    **Precipitații:** 0.0 mm

## What I verified

- The Docker image builds in Google Cloud Shell and the container returns the output shown above.
- The GitHub Actions workflow (docker-build) builds the image on every push to main. Run #1 finished successfully in 32 seconds. It only builds the image, it does not run the agent.

## Troubleshooting

Error: KeyError: 'GROQ_API_KEY' when starting the container.
Cause: the variable is not set in the current shell. In Google Cloud Shell it disappears when the session is stopped, and docker run -e GROQ_API_KEY only copies the variable if it exists.
Fix: set it again and check that it exists (this prints only the word setata, never the key):

    read -rs GROQ_API_KEY
    export GROQ_API_KEY
    echo ${GROQ_API_KEY:+setata}

## Limitations

- The MCP server is downloaded with uvx at every container start (the Downloading lines in the output), so startup is slower.
- The app prints only the final answer, not the individual tool calls.
- chuk-mcp-open-meteo is described by its author as a demonstration project, provided as-is. Weather data comes from Open-Meteo.
- The answer format is fixed in the agent instructions. I did not test questions that do not fit this format.
