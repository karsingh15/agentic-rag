# import indexing.main as indexing
from server.server import app
import uvicorn

# TODO: Update the folder structure
# TODO: Use .env file for loading the secret configs
def main():
    # indexing.indexing_func()
    uvicorn.run(app, host="0.0.0.0", port=8080)

if __name__ == "__main__":
    main()
