from google.adk.agents import Agent
from zoneinfo import ZoneInfo
import datetime



def get_weather(city:str) -> dict:

    """
    Retrieves the weather report for a given city
    
    :param city: The name of the city for which to retrieve the weather report.
    :type city: str
    :return: status and result or error message.
    :rtype: dict
    """

    if city.lower() == 'new york':
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degree celcius"
                "(77 degrees Fahrenheit)."
            )
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for {city} is not available"
           
        }


def get_current_time(city:str) -> dict:
    """
    Returns current time in a given city
    
    :param city: The name of the city for which to retrieve the curren time.
    :type city: str
    :return: status and result or error message.
    :rtype: dict
    """

    if city.lower() == "new york":
        tz_identifier = "America/New_York"

    else:
        return {
            "status":"error",
            "error_message":(
                f'Sorry, I dont have information for {city}.'
            )

        }
    
    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status":"success", "report":report}

root_agent = Agent(
    name = "weather_time_agent",
    model = "gemini-2.5-flash",
    description = (
        "Agent to answer questions about time and weather about in the city"
    ),
    instruction = (
        "You are a helpful agent who can answer user questions about the time and weather in a city."
    ),
    tools = [get_weather, get_current_time]
    
)




