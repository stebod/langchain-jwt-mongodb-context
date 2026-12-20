import voyageai

from config import config

class EmbeddingsProvider():

    def __init__(self) -> None:
        self.voyage_client = voyageai.Client(config.voyage_api_key)
        

    def get_embeddings(self, input_docs, input_type):
        response = self.voyage_client.embed(
            input_docs,
            model=config.voyage_model,
            input_type=input_type,
            output_dtype="float",
            output_dimension = config.voyage_dimensions
        )

        return response.embeddings

embeddings_provider = EmbeddingsProvider()
