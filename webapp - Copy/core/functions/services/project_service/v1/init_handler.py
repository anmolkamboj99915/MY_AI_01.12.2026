from core.main_course.llm.llm import LLMClient
from core.functions.agents.planner_agent import PlannerAgent
from core.functions.agents.code_generator import CodeGenerator
from core.functions.builder.project_builder import ProjectBuilder
from core.functions.agents.fixer_agent import FixerAgent
from core.functions.agents.reviewer_agent import ReviewerAgent
from core.functions.agents.debugger_agent import DebuggerAgent
from core.functions.validator.project_validator import ProjectValidator
from core.functions.logging.logger.logger import logger


def initialize_components(request_id=None):

    try:
        try:
            llm = LLMClient()
        except Exception as e:
            logger.critical(f"LLM initialization failed → {e}", extra={"request_id": request_id})
            raise

        planner = PlannerAgent(llm)
        generator = CodeGenerator(llm)
        builder = ProjectBuilder()
        fixer = FixerAgent(llm)
        reviewer = ReviewerAgent(llm)
        debugger = DebuggerAgent(llm)
        validator = ProjectValidator()

        return {
            "planner": planner,
            "generator": generator,
            "builder": builder,
            "fixer": fixer,
            "reviewer": reviewer,
            "debugger": debugger,
            "validator": validator,
        }

    except Exception as e:
        logger.critical(f"Initialization failed → {e}", extra={"request_id": request_id})
        raise