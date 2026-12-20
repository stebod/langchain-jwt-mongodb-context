from langchain.agents import create_agent
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.mongodb import MongoDBSaver
from pymongo import MongoClient

from config import config
from models.session_entities import UserSessionContext 
from agent.mflix_tools import get_movies_about
from agent.tool_logging_middleware import log_request_thread_id, log_tool_calls

class AgentProvider:
    def __init__(self) -> None:
        self.agent = None

    
    async def init_agent(self):
        model = ChatOpenAI(
            model=config.model_id,
            base_url=config.llm_base_url,
            api_key=config.llm_api_key,   # type: ignore[arg-type]
            temperature=config.model_temperature,
        )

        mongo_client = MongoClient(config.mongo_conn_str)
        checkpointer = MongoDBSaver(mongo_client, db_name=config.mongo_checkpoint_db_name)

        self.agent = create_agent(
            model=model,
            tools=[
                get_movies_about,
            ],
            context_schema=UserSessionContext,
            middleware=[
                log_request_thread_id, # type: ignore[arg-type]
                log_tool_calls # type: ignore[arg-type]
            ],
            checkpointer=checkpointer,
        )

    async def generate(self, request_prompt: str, session_context: UserSessionContext):
        try:

            message_stream = self.agent.astream(
                {"messages": [{"role": "user", "content": request_prompt}]},
                {"configurable": {"thread_id": session_context.session_id}},
                stream_mode="messages",
                context= session_context
            )

            async for message_chunk, _metadata in message_stream:
                if not isinstance(message_chunk, (AIMessage, AIMessageChunk)):
                    continue
                text = message_chunk.text
                if text:
                    yield text

        except Exception as e:
            print(e)
            yield f"Error: {str(e)}"

agent_provider = AgentProvider()
