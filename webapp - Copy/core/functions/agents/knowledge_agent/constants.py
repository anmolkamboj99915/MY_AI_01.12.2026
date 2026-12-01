# --------------------------------------------------
# INTENTS
# --------------------------------------------------

INTENT_DEBUG = "debug"
INTENT_BUILD = "build"
INTENT_OPTIMIZE = "optimize"
INTENT_EXPLAIN = "explain"

ALL_INTENTS = {
    INTENT_DEBUG,
    INTENT_BUILD,
    INTENT_OPTIMIZE,
    INTENT_EXPLAIN,
}

DEFAULT_INTENT = INTENT_BUILD


# --------------------------------------------------
# STRATEGIES
# --------------------------------------------------

STRATEGY_DIRECT = "direct"
STRATEGY_EXPLORATORY = "exploratory"
STRATEGY_DEEP = "deep"

ALL_STRATEGIES = {
    STRATEGY_DIRECT,
    STRATEGY_EXPLORATORY,
    STRATEGY_DEEP,
}

DEFAULT_STRATEGY = STRATEGY_EXPLORATORY


# --------------------------------------------------
# PIPELINE LIMITS
# --------------------------------------------------

MAX_CONTEXT_LENGTH = 4000
MAX_CHUNKS = 5
MAX_ITEMS = 6


# --------------------------------------------------
# MEMORY LIMITS
# --------------------------------------------------

MAX_KNOWLEDGE_MEMORY = 100
MAX_FAILURE_MEMORY = 100
MAX_FEEDBACK_MEMORY = 200
MAX_CACHE_MEMORY = 50


# --------------------------------------------------
# CONFIDENCE
# --------------------------------------------------

MIN_CONFIDENCE_TO_STORE = 0.3


# --------------------------------------------------
# RETRIEVAL
# --------------------------------------------------

DEFAULT_SOURCES = ("internal",)


# --------------------------------------------------
# LOG TAGS (OPTIONAL BUT USEFUL)
# --------------------------------------------------

LOG_KNOWLEDGE = "[KNOWLEDGE]"
LOG_PIPELINE = "[PIPELINE]"
LOG_CACHE = "[CACHE]"
LOG_ERROR = "[ERROR]"