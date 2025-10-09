import os
import time
from rq import SimpleWorker, Queue
from rq.connections import Connection
from pymongo import MongoClient
from retrieval.main import retrieve_answer
import redis

# Setup Redis connection for RQ (valkey)
redis_conn = redis.Redis(host='localhost', port=6379, db=0)
queue = Queue('rag-queries', connection=redis_conn)

# Setup MongoDB connection
mongo_client = MongoClient('mongodb://localhost:27017/')
db = mongo_client['rag_jobs']
collection = db['job_status']

def process_query(job_id, query):
    # Update job status to 'processing'
    collection.update_one({'job_id': job_id}, {'$set': {'status': 'processing'}}, upsert=True)
    try:
        answer = retrieve_answer(query)
        # Update job status to 'completed' and store answer
        collection.update_one({'job_id': job_id}, {'$set': {'status': 'completed', 'answer': answer}}, upsert=True)
    except Exception as e:
        collection.update_one({'job_id': job_id}, {'$set': {'status': 'failed', 'error': str(e)}}, upsert=True)
    return True

if __name__ == '__main__':
    with Connection(redis_conn):
        worker = SimpleWorker([queue])
        worker.work()
