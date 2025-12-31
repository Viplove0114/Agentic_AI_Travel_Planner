# Agentic Travel Planner 🌍✈️

An intelligent, AI-driven travel planning system built with **LangChain**, **Google Gemini**, and **Streamlit**.

## Multi-Agent Workflow
This project uses a collaborative **Researcher-Writer** architecture:
1.  **Researcher Agent (Gemini-3-Flash)**: Gathers factual data using tools (Flights, Hotels, Weather, etc.).
2.  **Writer Agent (GPT-5.2)**: Polishes the raw research into a luxury, high-quality itinerary.

## Project Structure
- `app.py`: Streamlit user interface.
- `agent.py`: Multi-agent orchestration logic.
- `tools.py`: Modular tools for data retrieval.
- `json_data/`: Local flight, hotel, and places data.
- `.env`: API key configuration.

## Setup Instructions

1. **Environment Setup**:
   ```bash
   conda activate agentic_planner
   pip install langchain langchain-google-genai langchain-openai streamlit pandas openmeteo-requests requests-cache retry-requests numpy python-dotenv
   ```

2. **API Keys**:
   Add both to your `.env` file:
   ```
   GOOGLE_API_KEY=...
   OPENAI_API_KEY=...
   ```

3. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## Workflow
1. User enters trip details in Streamlit.
2. **Gemini** researcher fetches all data using specialized tools.
3. **GPT-5.2** writer receives the data and crafts a professional itinerary.
4. The final plan is displayed in the dashboard.

## Detailed Analysis

### 1. Travel Tools (`tools.py`)
| Tool | Advantages | Disadvantages |
| :--- | :--- | :--- |
| **Flight Search** | Predictable, uses local datasets, no API latency. | Static data; does not reflect real-time price changes. |
| **Hotel Rec** | Fast filtering by stars/price, reliable results. | Limited to the provided `hotels.json` inventory. |
| **Place Discovery** | Great for localized suggestions based on ratings. | Static POI list; misses temporary events or closings. |
| **Weather Forecast** | Dynamic, real-time data from Open-Meteo API. | Requires internet; outside the 16-day window is a guess. |
| **Budget Estimator** | Logical, consistent cost breakdown including food. | Simplified; doesn't account for surge pricing or taxes. |

### 2. Testing Suite (`test_tools.py`)
- **Advantages**: 
    - Enables rapid, isolated verification of individual tool logic.
    - Prevents regressions when data schemas or API parameters change.
    - Much faster and cheaper than testing via the full Agent loop.
- **Disadvantages**:
    - Does **not** test agent reasoning or how the LLM interprets tool output.
    - Limited scope (unit testing vs. integration testing).

### 3. Multi-Agent System (`agent.py`)
| Agent | Role | Advantages | Disadvantages |
| :--- | :--- | :--- | :--- |
| **Researcher (Gemini)** | Data Gathering | Extremely fast tool calling, low latency, efficient logic. | Can be less "creative" in narrative descriptions. |
| **Writer (GPT-5.2)** | Presentation | Exceptional prose, sophisticated tone, luxury formatting. | Higher latency and higher token costs. |

**The Handover Benefit**: By separating Research from Writing, we ensure the "heavy lifting" (data access) is done by a fast model, while the "polishing" (user experience) is handled by the most advanced model available.

## Future Improvements
- Multi-city trip support.
- PDF export for itineraries.
- Integration with live flight/hotel booking APIs.
