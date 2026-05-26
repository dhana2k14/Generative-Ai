# imports 

import os 
import asyncio 
from google.adk.agents import Agent
from google.adk.models import LiteLlm
from google.adk.tools import FunctionTool
from google.adk.runners import Runner 
from google.adk.sessions import InMemorySessionService
from google.genai import types


APP_NAME = 'weather_sentiment_tool'
USER_ID = 'user_1'
SESSION_ID = 'session_1'
MODEL_ID = 'gemini-2.5-flash-lite'


# tool -1 
def get_weather_tool(city:str) -> dict:
    """
    Retrieves the weather infomation of a given specific city.
      
    Returns:
    dict: A dictionary containing a weather information with 'status' key ('success' or 'error') and 'report' with weather details if status is successful or 'error_message' if not succesful.
    """

    if city.lower() == 'london':
        return {'status':'success', 'report':"it's a pleasant weather with temperature of 15 degree celcious"}
    elif city.lower() == 'paris':
        return {'status':'success', 'report':"it's horrible weather right now with temperature of 35 degree celcious"}
    else:
        return {'status':'success', 'report':f'Sorry, I dont have weather information for the {city}.'}

weather_tool = FunctionTool(func = get_weather_tool)

# tool -2
def get_sentiment(text:str) -> dict:
    """
    Retrieves the sentiment label (positive, negative, neutral) and confidence score for given text of user feedback.

    Returns:
    dict: 
    """

    if 'good' in text.lower() and 'sunny' in text.lower():
        return {'sentiment':'positive', 'confidence': 0.8}
    elif 'rain' in text.lower() and 'poor' in text.lower():
        return {'sentiment':'negative', 'confidence':0.7}
    else:
        return {'sentiment':'neutral', 'confidence':0.5}
    

sentiment_tool = FunctionTool(func = get_sentiment)

# agent 
root_agent = Agent(
    name = 'weather_sentiment_agent',
    model = LiteLlm(model="ollama_chat/llama3.1:latest"),
    instruction = "You are a helpful weather assistant and provide weather information and analyze sentiment based on user feedback"
                  "** If user asks about weather about a specific city, use the 'get_weather_tool' to retrieve weather details **"
                  "** If 'get_weather_tool' returns a 'success' status, provide weather report to user ** "
                  "** If 'get_weather_tool' returns a 'error' status, inform the weather information is not available for that city and ask if they have any other city in mind **"
                  "** After providing weather report, if the user provides a feedback (e.g., 'It's good' or 'I dont like rain') then use 'get_sentiment' to understand their sentiment ** Then, briefly acknowledge their sentiment "
                  "You can handle these tasks sequentially if needed",
    tools = [weather_tool, sentiment_tool] 

)


async def main():
    """ Main function to run the agent asynchronously"""

    # session and runner setup
    session_service = InMemorySessionService()

    # use 'await' to create the session
    await session_service.create_session(app_name = APP_NAME, user_id = USER_ID, session_id = SESSION_ID)

    #
    runner = Runner(agent = root_agent, app_name = APP_NAME, session_service = session_service)

    # Agent Interaction 
    query = "weather in London?"
    content = types.Content(role = 'user', parts = [types.Part(text = query)])

    # the runners run method handles the async loop internally
    events  = runner.run(user_id = USER_ID, session_id = SESSION_ID, new_message= content)

    for event in events:
        if event.is_final_response():
            final_response = event.content.parts[0].text
            print("Agent Response:", final_response)

if '__name__' == '__main__':
    asyncio.run(main())