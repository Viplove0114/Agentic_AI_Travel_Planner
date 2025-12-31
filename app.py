import streamlit as st
import os
from datetime import datetime, timedelta
from agent import run_travel_planner_system

# Page Configuration
st.set_page_config(
    page_title="Agentic Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
        font-weight: bold;
    }
    .stTextInput>div>div>input {
        background-color: #262730;
        color: white;
    }
    .itinerary-card {
        background-color: #1e2130;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 5px solid #ff4b4b;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🌍 Agentic AI Travel Planner")
    st.markdown("---")

    # Sidebar for inputs
    with st.sidebar:
        st.header("Trip Details")
        source = st.selectbox("From", ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Jaipur", "Goa"])
        destination = st.selectbox("To", ["Goa", "Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Jaipur"])
        
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() + timedelta(days=1))
        with col2:
            end_date = st.date_input("End Date", datetime.now() + timedelta(days=4))
            
        budget = st.number_input("Budget (INR)", min_value=5000, value=20000, step=1000)
        
        st.subheader("Advanced Settings")
        researcher_model = st.selectbox(
            "Researcher Model (Gemini)", 
            ["gemini-1.5-flash", "gemini-3-flash-preview"], 
            index=1,
            help="Switch to 1.5-flash if you hit 429 rate limits."
        )
        
        preferences = st.text_area("Additional Preferences", "e.g., Beach resorts, Historical sites, Vegetarian food")
        
        plan_btn = st.button("Generate My Itinerary")

    if plan_btn:
        if source == destination:
            st.error("Source and destination cannot be the same!")
            return

        with st.spinner("Our AI Agent is researching flights, hotels, and attractions..."):
            try:
                query = f"I want to plan a trip from {source} to {destination} from {start_date} to {end_date}. My total budget is around {budget}. My preferences are: {preferences}. Also include weather forecast and a detailed day-wise itinerary."
                
                agent_output = run_travel_planner_system(query, researcher_model=researcher_model)
                
                # Display Results
                st.subheader("Your Personalized Itinerary")
                st.markdown("---")
                
                # Using a container for better layout
                st.markdown(f'<div class="itinerary-card">{agent_output}</div>', unsafe_allow_html=True)
                
                # Add a success message
                st.success("Itinerary generated successfully!")
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Make sure your GOOGLE_API_KEY is correctly set in the .env file.")

    # Footer
    st.markdown("---")
    st.markdown("<p style='text-align: center;'>Built with LangChain, Gemini, GPT-5.2 & Streamlit</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
