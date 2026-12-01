# python -m core.functions.agents.code_generator.tests.test_agent_bus

from core.functions.agents.code_generator.collaboration import build_feedback_system
from core.functions.agents.code_generator.tests.mock_agent_bus import MockAgentBus


def run_test():
    mock_bus = MockAgentBus()

    fb = build_feedback_system(agent_bus=mock_bus)

    for i in range(10):
        print(f"\n========== RUN {i} ==========")

        result = fb.process(
            file_path=f"file_{i}.py",
            code="print('hello')"
        )

        print("RESULT:", result)

        # 🔒 Assertions (critical validation)
        assert isinstance(result, dict), "Result is not dict"
        assert isinstance(result.get("issues"), list), "Issues not list"
        assert isinstance(result.get("fixes"), list), "Fixes not list"
        assert isinstance(result.get("retry_required"), bool), "Retry flag invalid"


if __name__ == "__main__":
    run_test()