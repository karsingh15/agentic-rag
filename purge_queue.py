from rq import Queue
import redis

redis_conn = redis.Redis(host='localhost', port=6379, db=0)
queue = Queue('rag-queries', connection=redis_conn)
queue.empty()
print("Queue purged!")