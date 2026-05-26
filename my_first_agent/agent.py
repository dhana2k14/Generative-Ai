from google.adk.agents.llm_agent import Agent

# mock tool 
def get_current_time(city:str) -> dict:

    """Returns the mock time in a specified city."""
    return{'status':'success', 'city':city, 'time':'10.20 AM'}


root_agent = Agent(
    model='gemini-2.5-flash-lite',
    name='root_agent',
    description='Tells the current time in a City.',
    instruction='You are a helpful assistant to tell the current time in cities. Use the get_current_time tool for this purpose',
    tools = [get_current_time]
)


