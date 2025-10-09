# import indexing.main as indexing
from retrieval.main import process_user_query
from server.server import app
import uvicorn

def main():
    # indexing.indexing_func()
    # process_user_query()
    uvicorn.run(app, host="localhost", port=8080)

if __name__ == "__main__":
    main()
