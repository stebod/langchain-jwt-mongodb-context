import os
from dotenv import load_dotenv

# Take environment variables from .env and load them into os.environ
load_dotenv()

# LLM configs
llm_base_url = os.environ.get("LLM_BASE_URL", "")
llm_api_key = os.environ.get("LLM_API_KEY", "")
model_id = os.environ.get("LLM_MODEL_ID", "")
model_temperature = 0

# VoyageAI configs
voyage_base_url = "https://ai.mongodb.com/v1/embeddings"
voyage_api_key = os.environ.get("VOYAGE_API_KEY", "")
voyage_model = "voyage-4"
voyage_dimensions = 1024 

# MongoDB driver configs (used in reviews_provider)
mongo_conn_str = os.environ.get("MDB_CONNECTION_STRING", "")

# JWT session configs
jwt_secret = os.environ.get("JWT_SECRET", "")
jwt_algorithm = "HS256"
jwt_expire_hours = 24
mongo_sessions_db_name = "langgraph_jwt_sessions"
mongo_sessions_coll = "session"

# LangGraph checkpoint configs
mongo_checkpoint_db_name = "langgraph_jwt_agent"
mongo_movies_db_name = "sample_mflix"
mongo_movies_db_coll = "demo_embedded_movies"
mongo_movies_vector_idx = 'demo_vector_index'
mongo_movies_vector_path = 'voyage4-float'
