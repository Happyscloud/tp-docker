import os, redis
from flask import Flask
app = Flask(__name__)
cache = redis.Redis(host=os.getenv("REDIS_HOST", "redis"), port=6379, socket_connect_timeout=3)
@app.route("/")
def index(): return f"Bonjour ! Cette page a été vue {cache.incr('visites')} fois.\n"
