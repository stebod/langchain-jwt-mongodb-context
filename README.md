# LangChain JWT session context with MongoDB

A proof of concept demonstrating how to enforce application-level constraints in LangChain by injecting session data directly into tool calls—keeping those rules under server control instead of leaving them up to the LLM.

In this demo, the constraint is a user's preferred movie genres. MongoDB handles the entire state layer: it acts as both the **session store** (persisting user preferences) and the **LangChain/LangGraph checkpoint store** (persisting conversation history), while also powering the filtered vector search.

When a session starts, the client receives a signed JWT containing a `session_id`. On every subsequent turn, the client passes that token in the `Authorization` header. The backend verifies the token, loads the user's genres from MongoDB, and injects them into the agent's runtime context. The model only writes a plaintext search query—the tool silently applies the genre filter behind the scenes.

## How a turn works

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI
    participant Mongo as MongoDB
    participant Agent as LangChainAgent
    Client->>API: POST /init-session (preferred_genres)
    API->>Mongo: Store session_id & genres
    API-->>Client: Signed JWT (session_id)
    Client->>API: POST /complete or /stream (Bearer JWT)
    API->>Mongo: Load session by session_id
    API->>Agent: Prompt + UserSessionContext
    Agent->>Mongo: Vector search filtered by preferred_genres
    Agent-->>Client: Movie recommendations
```

1. **Create a session:** `POST /init-session` accepts a non-empty list of preferred genres, saves a new session document to MongoDB, and returns a bearer token (see [`01_agent_implementation/fastapi_main.py`](https://www.google.com/search?q=01_agent_implementation/fastapi_main.py)).
2. **Issue the token:** The token is an HS256 JWT containing `session_id`, `iat`, and `exp`, valid for 24 hours (see [`01_agent_implementation/providers/jwt_session_provider.py`](https://www.google.com/search?q=01_agent_implementation/providers/jwt_session_provider.py)).
3. **Authenticate each turn:** `POST /complete` and `POST /stream` require `Authorization: Bearer <token>`. The server verifies the JWT, fetches the matching session, and rejects requests with missing or invalid credentials.
4. **Share context and checkpoints:** The agent is initialized with `context_schema=UserSessionContext` and invoked with the loaded session as `context`. The same `session_id` doubles as the LangGraph `thread_id`, so follow-up turns resume the conversation from checkpoints stored in MongoDB's `langgraph_jwt_agent` database. Session documents are stored separately in `langgraph_jwt_sessions.session`.
5. **Isolate tool parameters:** The agent's sole tool, `get_movies_about`, exposes only `plaintext_topic_description` to the LLM. The genre filter is read from `runtime.context.preferred_genres`, keeping it completely out of the model's reach (see [`01_agent_implementation/agent/mflix_tools.py`](https://www.google.com/search?q=01_agent_implementation/agent/mflix_tools.py)).
6. **Run the filtered vector search:** The tool embeds the query with Voyage `voyage-4` (1024 dimensions) and executes `$vectorSearch` on `sample_mflix.demo_embedded_movies` (index `demo_vector_index`, path `voyage4-float`), applying `genres: { $in: <session genres> }` as a pre-filter (see [`01_agent_implementation/providers/mongo_handler.py`](https://www.google.com/search?q=01_agent_implementation/providers/mongo_handler.py)).

## Repository layout

- **[`00_db_setup/`](https://www.google.com/search?q=00_db_setup/)** — Sample movie catalog and search index setup.
  * [`vector_index_definition.json`](https://www.google.com/search?q=00_db_setup/vector_index_definition.json): MongoDB Vector Search index definition for 1024-dimensional `voyage4-float` embeddings with `genres` configured as a filter field.
  * [`sample_docs/sample_mflix_demo_embedded_movies.json`](https://www.google.com/search?q=00_db_setup/sample_docs/sample_mflix_demo_embedded_movies.json): Extended-JSON dump of the movie documents with precomputed embeddings.

- **[`01_agent_implementation/`](https://www.google.com/search?q=01_agent_implementation/)** — The FastAPI service, including the LangChain agent, movie-search tool, JWT and MongoDB providers, and configuration.
  * [`Dockerfile`](https://www.google.com/search?q=01_agent_implementation/Dockerfile): Builds a Python 3.13 container listening on `0.0.0.0:8080`.
  * [`requirements.txt`](https://www.google.com/search?q=01_agent_implementation/requirements.txt): Pinned Python dependencies.


- **[`02_tests/`](https://www.google.com/search?q=02_tests/)** — Standalone notebooks that call the running API over HTTP (`http://localhost:8080`) without importing any application code.
  * [`new_york_genre_sessions.ipynb`](https://www.google.com/search?q=02_tests/new_york_genre_sessions.ipynb): Exercises `POST /complete`.
  * [`new_york_genre_sessions_stream.ipynb`](https://www.google.com/search?q=02_tests/new_york_genre_sessions_stream.ipynb): Exercises `POST /stream`.



## Getting started

### 1. Load the movie catalog

Import the sample documents into `sample_mflix.demo_embedded_movies`:

```bash
mongoimport \
  --uri "$MDB_CONNECTION_STRING" \
  --db sample_mflix \
  --collection demo_embedded_movies \
  --file 00_db_setup/sample_docs/sample_mflix_demo_embedded_movies.json \
  --jsonArray
```

Create an Atlas Vector Search index named `demo_vector_index` on that collection using [`00_db_setup/vector_index_definition.json`](https://www.google.com/search?q=00_db_setup/vector_index_definition.json). The app automatically creates a unique index on `session_id` at startup, while the session database (`langgraph_jwt_sessions`) and checkpoint database (`langgraph_jwt_agent`) are initialized on first use.

### 2. Configure environment variables

Create `01_agent_implementation/.env`. The Docker image excludes this file from the build and expects real values passed at runtime via `--env-file`:

```bash
LLM_BASE_URL=
LLM_API_KEY=
LLM_MODEL_ID=
VOYAGE_API_KEY=
MDB_CONNECTION_STRING=
JWT_SECRET=
```

`LLM_BASE_URL` must point to an OpenAI-compatible chat endpoint. Query embeddings are fetched from Voyage at `https://ai.mongodb.com/v1/embeddings` using `VOYAGE_API_KEY`.

### 3. Build and run the API

The [`01_agent_implementation/Dockerfile`](https://www.google.com/search?q=01_agent_implementation/Dockerfile) uses `python:3.13-slim` and launches the server with the following entrypoint command:

```dockerfile
ENTRYPOINT ["fastapi", "run", "fastapi_main.py", "--host", "0.0.0.0", "--port", "8080"]
```

Build the image and start the container:

```bash
docker build -t langchain-jwt-agent 01_agent_implementation

docker run --rm -p 8080:8080 \
  --env-file 01_agent_implementation/.env \
  langchain-jwt-agent
```

### 4. Try it with the notebooks

With the API running on port 8080, open either notebook in `02_tests/` and run all cells. Each notebook spins up two sessions—one for `Action` and one for `Comedy`—and sends the exact same prompt to both:

> *"Recommend movies that take place in New York."*

Because each request is filtered by the genres stored for its session, the two responses come back with completely different recommendations.

