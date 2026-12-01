import time
import random


class MockAgentBus:
    def send(self, agent_name, message, context=None):
        
        mode = random.choice([
            "success",
            "delay",
            "malformed",
            "none",
            "error"
        ])

        print(f"[MOCK BUS] Mode: {mode}")

        if mode == "success":
            return {
                "issues": ["Missing import os"],
                "fixes": ["Add: import os"],
                "meta": {"confidence": 0.9}
            }

        elif mode == "delay":
            time.sleep(10)  # triggers timeout
            return {
                "issues": ["Delayed issue"],
                "fixes": ["Delayed fix"]
            }

        elif mode == "malformed":
            return {
                "issues": "this should be list",  # wrong type
                "fixes": None
            }

        elif mode == "none":
            return None

        elif mode == "error":
            raise Exception("Simulated agent crash")