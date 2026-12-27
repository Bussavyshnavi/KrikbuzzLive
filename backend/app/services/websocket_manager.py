
from collections import defaultdict
import asyncio


class ConnectionManager:

    def __init__(self):
        self.connections = defaultdict(set)

    async def connect(self, match_id: str):
        queue = asyncio.Queue()
        self.connections[match_id].add(queue)
        return queue

    def disconnect(self, match_id: str, queue):
        self.connections[match_id].discard(queue)

        if not self.connections[match_id]:
            self.connections.pop(match_id, None)

    async def broadcast(self, match_id: str, message: dict):
        queues = list(self.connections.get(match_id, set()))

        for queue in queues:
            await queue.put(message)


manager = ConnectionManager()
