import asyncio
import nest_asyncio
import streamlit as st
from dotenv import load_dotenv
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ibm import ChatWatsonx
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI


# Enable nested event loops for Streamlit

nest_asyncio.apply()


load_dotenv()
llm = ChatOpenAI(temperature=0.2)

# os.environ["WATSONX_APIKEY"] = os.getenv("WATSONX_APIKEY")
# os.environ["WATSONX_URL"] = os.getenv("WATSONX_URL")
# os.environ["WATSONX_PROJECT_ID"] = os.getenv("WATSONX_PROJECT_ID")
# llm = ChatWatsonx(
#     project_id=os.getenv("WATSONX_PROJECT_ID"),
#     model_id=os.getenv("WATSONX_MODEL_ID"),
#     url=os.getenv("WATSONX_URL"),
# )


@st.cache_resource
def init_agent():
    async def _init():
        try:
            client = MultiServerMCPClient(
                {
                    "Crypto": {
                        "url": "http://127.0.0.1:8080/mcp",
                        "transport": "streamable_http"
                    }
                }
            )
            tools = await client.get_tools()
            return create_react_agent(llm, tools)
        except Exception as e:
            st.error(f"Error initializing MCP agent: {e}")
            return None

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_init())


agent = init_agent()


st.title("MCP Crypto for Pengyi")

# Initialize message history
if "messages" not in st.session_state:
    st.session_state.messages = []


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])



async def get_agent_response(agent, user_input):
    result = await agent.ainvoke({"messages": user_input})
    return result["messages"][-1].content



if user_input := st.chat_input("Enter your instruction or incident JSON..."):
    st.chat_message("user").markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    if agent is None:
        response = "The agent is not available. Please verify that the MCP is running at http://127.0.0.1:8080/mcp."
    else:
        try:
            loop = asyncio.get_event_loop()
            response = loop.run_until_complete(get_agent_response(agent, user_input))
        except Exception as e:
            response = f"Error invoking the agent: {e}"

    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
