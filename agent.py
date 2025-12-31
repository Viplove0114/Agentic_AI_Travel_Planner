import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, SystemMessage
from tools import flight_search, hotel_recommendation, place_discovery, weather_forecast, budget_estimator

# Load environment variables
load_dotenv()

def get_multi_agent_executor(researcher_model="gemini-3-flash-preview"):
    """
    Creates a Multi-Agent System:
    1. Researcher (Gemini): Gathers facts using tools.
    2. Writer (GPT-5.2): Polishes the itinerary into a luxury format.
    """
    
    # --- Agent 1: The Researcher (Gemini) ---
    researcher_llm = ChatGoogleGenerativeAI(
        model=researcher_model,
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        max_retries=5  # Added to handle 429 errors gracefully
    )

    tools = [
        flight_search,
        hotel_recommendation,
        place_discovery,
        weather_forecast,
        budget_estimator
    ]

    researcher_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior Travel Researcher. Your job is to gather ACCURATE data for a trip.
            You can suggest some alternative options if the first option is not available or not affordable.
        
        Mandatory Steps:
        1. Search for flights (cheapest & fastest).
        2. Find top-rated hotels (matches budget/stars).
        3. Discover popular attractions.
        4. Check the weather forecast for the dates.
        5. Calculate the estimated budget.
        
        OUTPUT FORMAT:
        Return a detailed summary of all findings. Do NOT worry about formatting/style. 
        Just report the raw data, prices, times, and facts clearly.
        """),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    researcher_agent = create_tool_calling_agent(researcher_llm, tools, researcher_prompt)
    researcher_executor = AgentExecutor(
        agent=researcher_agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )

    # --- Agent 2: The Writer (GPT-5.2) ---
    writer_llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
         
        temperature=0.7,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

    return researcher_executor, writer_llm

def run_travel_planner_system(query: str, researcher_model="gemini-3-flash-preview"):
    """
    Orchestrates the workflow between Researcher and Writer.
    """
    researcher, writer = get_multi_agent_executor(researcher_model=researcher_model)
    
    # Step 1: Research
    print("--- Starting Research Phase ---")
    research_result = researcher.invoke({"input": query})
    raw_data = research_result['output']
    
    # Step 2: Writing/Polishing
    print("--- Starting Writer Phase ---")
    writer_messages = [
        SystemMessage(content="""You are a Luxury Travel Consultant and Professional Writer.
        Your goal is to take raw research data and transform it into a breathtaking, perfectly formatted itinerary.
        
        Instructions:
        - Use beautiful Markdown (headers, bullet points, bold text).
        - Create a "Day-by-Day" flow that feels like a story.
        - Add a "Pro Tip" for each day based on the data.
        - Ensure the Budget Breakdown is clear and easy to read.
        - Tone: Sophisticated, exciting, and helpful.
        - If the weather is bad, suggest indoor alternatives politely.
        """),
        HumanMessage(content=f"Here is the research data for the trip:\n{raw_data}")
    ]
    
    final_itinerary = writer.invoke(writer_messages)
    return final_itinerary.content

if __name__ == "__main__":
    # Test run
    # q = "Plan a luxury trip to Mumbai from Delhi for 2 days next week. Budget 50k."
    # print(run_travel_planner_system(q))
    pass
