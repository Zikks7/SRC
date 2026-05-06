import redis
import os
port = int(os.getenv("REDDIS_PORT"))


def reddis_client():

    r = redis.Redis(
        host= os.getenv("REDDIS_HOST"),
        port = int(os.getenv("REDDIS_PORT")),
        decode_responses=True,
        username=os.getenv("REDDIS_USER"),
        password = os.getenv("REDDIS_PASS")
    )
    success = r.set('foo', 'bar')
    # True

    result = r.get('foo')
    # >>> bar

    return r

# >>> bar