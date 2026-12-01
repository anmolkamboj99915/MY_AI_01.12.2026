from core.logger import log_info, log_error 
from core.state_manager import StateManager
from core.scorer import Scorer
from core.agent import Agent

class LoopController:
    def __init__(self, max_iterations=12):
        self.max_iterations = max_iterations
        self.state = StateManager()
        self.retry_limit = 2
        
    def run(self, engine):
        self.state.reset()
        self._last_hash = None

        scorer = Scorer()
        best_score = 0
        agent = Agent()
        retry_count = 0
        
        for i in range(self.max_iterations):
            log_info(f"[LOOP] Iteration {i + 1}")

            if self.state.is_repeated(engine.code):
                if retry_count < self.retry_limit:
                    retry_count += 1
                    log_info(f"[LOOP] Repeated state detected. Retrying... ({retry_count})")
                    continue
                log_error("[LOOP] Repeated state detected. Breaking loop.")
                break

            issues = engine.analyze()

            if not issues:
                log_info("[LOOP] No issues found. System stable.")
                break

            plan = agent.plan(issues)
            batch = agent.select_batch(plan)
            issues = [step["issue"] for step in batch]

            current_hash = self.state.hash_issues(issues)

            if self._last_hash == current_hash:
                if retry_count < self.retry_limit:
                    retry_count += 1
                    log_info(f"[LOOP] Same issues repeating. Retrying... ({retry_count})")
                    continue
                log_error("[LOOP] Same issues repeating. Breaking loop.")
                break

            self._last_hash = current_hash

            log_info(f"[ANALYZER] Issues found: {len(issues)}")

            patches = engine.fix(issues)

            if not patches:
                log_error("[LOOP] No patches generated.")

                if retry_count < self.retry_limit:
                    retry_count += 1
                    log_info(f"[LOOP] Retrying... ({retry_count})")
                    continue

                break

            retry_count = 0

            if not isinstance(patches, list):
                log_error("[LOOP] Invalid patch format. Breaking loop.")
                break

            log_info(f"[FIXER] Patches received: {len(patches)} | {patches}")

            before_apply = engine.code
            apply_result = engine.apply(patches)

            if apply_result is None:
                log_error("[LOOP] Patch application failed (invalid patch).")

                if retry_count < self.retry_limit:
                    retry_count += 1
                    try:
                        engine.fixer.record_failure(engine.last_issues, patches)
                    except Exception:
                        pass

                    log_info(f"[LOOP] Retrying with new strategy... ({retry_count})")
                    continue

                break
            
            improved = agent.evaluate(before_apply, engine.code)
            if improved:
                retry_count = 0
            else:
                retry_count += 1
                log_error("[AGENT] No meaningful improvement.")

            test_result = engine.test() or {}
            runtime_ok = test_result.get("status") == "stable"

            score = scorer.score(len(issues), runtime_ok)

            if runtime_ok:
                log_info("[TESTER] Code execution stable.")
                validation = engine.validate()

                if validation.get("status") == "valid":
                    log_info("[VALIDATOR] Code validated successfully.")
                    best_score = max(best_score, score)
                    return engine.get_final_code()
                else:
                    log_error("[VALIDATOR] Validation failed. Continuing loop.")
            else:
                log_error(f"[TESTER] Error: {test_result.get('output')}")

            if not runtime_ok and score <= best_score:
                if retry_count < self.retry_limit:
                    retry_count += 1
                    log_info(f"[LOOP] No improvement but unstable. Retrying... ({retry_count})")
                    continue
                log_info("[LOOP] No improvement. Stopping.")
                break

            best_score = score

            if self.state.is_converged(engine.code):
                log_info("[LOOP] Converged. No further improvements.")
                break

        return engine.get_final_code()