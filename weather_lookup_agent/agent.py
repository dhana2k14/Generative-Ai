# imports 
import os
import asyncio
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types

import warnings 
# Ignore all warnings
warnings.filterwarnings('ignore')

import logging 
logging.basicConfig(level = logging.ERROR)

print('libraries are imported')


# @title Define the get weather tool
def get_weather_tool(city:str) -> dict:
    """
    Retrieves the current weather report of a given city.
    
    Args:
        city(str): The name of the city (for example, New York, London, Paris)

    Returns:
        dict: A dictionary containing the weather information. 
              Includes a 'status' key ('success' or 'error')
              If 'success', includes a 'report' key with weather information of a city.
              If 'error', includes a 'error_message' key 
    """

    print(f"---- Tool: get_weather_tool called for {city}. -----")

    city_normalized = city.lower().replace(" ", "")

    # mock weather db
    mock_weather_db = {
        "new york" : {'status':'success', 'report':'The weather in new york is sunny with temperature of 25 degree celcius.'},
        "paris": {'status':'success', 'report':'The weather in paris is sunny with temperature of 25 degree celcius.'},
        "london":{'status':'success', 'report':'The weather in London is sunny with temperature of 25 degree celcius.'}

    }

    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return f'Sorry, I dont have weather information for {city}'
    
# model set up


# @title Define Agent
root_agent  = Agent(
    name = "weather_agent_v1",
    model = 'gemini-2.5-flash',
    description = "Provides weather information for provided cities.",
    instruction = "You are a helpful weather assistant."
                    "When the user asks for the weather in a specific city"
                    "Use 'get_weather_tool' tool to find the information"
                    "If the tool returns an 'error', inform the user polietely"
                    "If the tool is succesful, provide weather information clearly",

    tools = [get_weather_tool] 
)

# @title Setup session service and Runner 
session_service = InMemorySessionService()

# define the constants for indentifying the interaction context.
APP_NAME = 'weather_tool_app',  
USER_ID = 'userid-1',
SESSION_ID = 'session-01'

# create the specific session where the conversation will happen
async def init_session(app_name:str, user_id:str, session_id:str):
    session = await session_service.create_session(
        app_name = APP_NAME,
        user_id = USER_ID,
        session_id = SESSION_ID
    )
    print("Session ID created: App= '{app_name}', User = '{user_id}', Session = '{session_id}'")
    return session 

# Runner : Runner orchestrates the agent execution loop.
runner = Runner(
    agent = root_agent,
    app_name = APP_NAME, 
    session_service = session_service 
)

# @title Define Agent Interaction Function 
async def call_agent_sync(query:str, runner, user_id, session_id):
    """ Sends the user query to the Agent and prints the final message"""
    print(f"\n >>> User Query: {query}")

    # Prepare the user's message in ADK format
    content = types.Content(role = 'user', parts = [types.Part(text = query)])
    final_response_text = "Agent did not produce a final response"

    async for event in runner.run_async(user_id = user_id, session_id = session_id, new_message = content):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response_text = event.content.parts[0].text

            elif event.actions and event.actions.escalate:
                final_response_text = f'Agent Escalated: {event.error_message or "No Error Message"}'
            
            break

# @title Run the Initial Conversation 

async def run_conversation():
    await call_agent_sync("What is the weather like in London", 
                            runner = runner, 
                            user_id = USER_ID, 
                            session_id=SESSION_ID)

if '__name__' == '__main__':
    try:
        asyncio.run(run_conversation())

    except Exception as e:
        print(f'A error occurred: {e}')




