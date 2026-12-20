from pymongo import AsyncMongoClient

from config import config
from models.session_entities import MovieGenre, UserSessionContext
from providers.embeddings_provider import embeddings_provider


class MongoHandler:
    def __init__(self) -> None:
        self.mdb_client = AsyncMongoClient(config.mongo_conn_str)
        self.mdb_movies_coll = self.mdb_client[config.mongo_movies_db_name][config.mongo_movies_db_coll]
        self.mdb_sessions_coll = self.mdb_client[config.mongo_sessions_db_name][config.mongo_sessions_coll]

    async def ensure_session_index(self) -> None:
        await self.mdb_sessions_coll.create_index("session_id", unique=True)

    async def insert_session(self, session: UserSessionContext) -> None:
        await self.mdb_sessions_coll.insert_one(
            {
                "session_id": session.session_id,
                "preferred_genres": [genre.value for genre in session.preferred_genres],
                "expires_at": session.expires_at,
            }
        )

    async def find_session(self, session_id: str):
        return await self.mdb_sessions_coll.find_one({"session_id": session_id})

    async def get_movies_about(self, plaintext_topic_description:str, genres: list[MovieGenre]):
        # Get the embedding of the query
        query_embedding = embeddings_provider.get_embeddings(
            input_docs = [plaintext_topic_description], 
            input_type = "query"
        )[0]

        pipeline = [
            {
                '$vectorSearch': {
                    'index': config.mongo_movies_vector_idx, 
                    'path': config.mongo_movies_vector_path, 
                    'queryVector': query_embedding, 
                    'numCandidates': 50, 
                    'limit': 10,
                    'filter': {
                        'genres': {
                            '$in': [genre.value for genre in genres]
                        }
                    }
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "title": 1,
                    "fullplot": 1,
                    "score": { "$meta": "vectorSearchScore" }
                }
            }
        ]

        cursor = await self.mdb_movies_coll.aggregate(pipeline)

        results_list = []
        async for temp_result in cursor:
            results_list.append(temp_result)
        
        return results_list


mongo_handler = MongoHandler()


