from core.functions.logging.logger import log_info, log_error


class PipelineOrchestrator:
    """
    Master orchestrator for Fixer v3.

    Responsibilities:
    - coordinate decision → planning → execution
    - handle retries intelligently
    - manage multi-file flow
    - track observability

    NOTE:
    - NON-DESTRUCTIVE
    - does NOT replace existing fixer logic
    """

    MAX_RETRIES = 3

    def __init__(
        self,
        decision_engine,
        flow_controller,
        observability
    ):
        self.decision_engine = decision_engine
        self.flow = flow_controller
        self.obs = observability

    def run(
        self,
        diagnoses,
        project_path,
        file_loader,
        file_writer,
        planner,
        patch_engine,
        safety_guard,
        diff_tracker,
        validator,
        sandbox,
        tester,
        semantic,
        adaptive_validator,
        version_manager,
        # intelligence
        root_cause_extractor=None,
        strategy_tree=None,
        confidence_engine=None,
        exploration_controller=None,
        reinforcement_engine=None,
        failure_memory=None,
        request_id=None,
        error_clusterer=None,
        fix_deduplicator=None,
        context_retriever=None,
        parallel_simulator=None,
        dependency_graph=None,
        impact_analyzer=None,
        semantic_diff_engine=None,
        regression_detector=None,
        differential_tester=None,
        symbol_table=None,
        consistency_validator=None,
        contract_validator=None,
        pattern_generalizer=None,
        strategy_learning_engine=None,
        goal_generator=None,
        self_improvement_loop=None,
        retry_intelligence=None,
        safe_refactor_engine=None,
        batch_executor=None,
        rollback_graph=None,
        refactor_planner=None,
        runtime_analyzer=None,
        smart_test_generator=None,
    ):
        """
        Main orchestration entry
        """

        if not isinstance(diagnoses, list):
            return {"fixed": [], "failed": ["invalid_input"]}

        fixed = []
        failed = []
        
        # 🔥 cluster errors
        if error_clusterer:
            grouped = error_clusterer.cluster(diagnoses)
            diagnoses = []
            for cluster in grouped.values():
                diagnoses.extend(cluster)

        # 🔥 dependency graph
        dep_graph = None
        if dependency_graph:
            try:
                dep_graph = dependency_graph.build(project_path)
            except Exception:
                dep_graph = None

        for item in diagnoses:
            
            if not isinstance(item, dict):
                continue

            file_path = item.get("file")
            fixes = item.get("fixes") if isinstance(item.get("fixes"), list) else [] 
            error_context = item.get("errors") or ""

            if fix_deduplicator:
                fixes = fix_deduplicator.filter(fixes, error_context)
                
                # 🔒 ensure still valid list
                if not fixes:
                    continue

            if context_retriever:
                try:
                    memory_adapter = failure_memory if hasattr(failure_memory, "memory") else None

                    extra = context_retriever.retrieve(
                        error_context,
                        memory_adapter=memory_adapter
                    )
                except Exception:
                    extra = []
                    
                if isinstance(fixes, list):
                    fixes = fixes + [
                        x.get("value")
                        for x in extra
                        if isinstance(x, dict) and x.get("value") is not None
                    ]

            if not file_path:
                continue
            
            # 🔥 apply refactor plan (safe position AFTER file validation)
            if refactor_planner and dep_graph:
                try:
                    refactor_plan = refactor_planner.plan(file_path, dep_graph, fixes)
                    if refactor_plan:
                        fixes = []
                        for step in refactor_plan:
                            fixes.extend(step.get("fixes", []))
                except Exception:
                    pass

            try:
                if not callable(file_loader):
                    raise RuntimeError("[Pipeline] file_loader must be callable")

                original_code = file_loader(file_path)

                if original_code is None or not isinstance(original_code, str):
                    failed.append(file_path)
                    continue
                
                if dep_graph:
                    try:
                        if hasattr(dependency_graph, "get_dependents"):
                            related = dependency_graph.get_dependents(dep_graph, file_path)
                        else:
                            related = []
                    except Exception:
                        related = []

                    if self.obs:
                        self.obs.log_event("dependencies", {
                            "file": file_path,
                            "dependents": related
                        })

                if self.obs:
                    self.obs.log_event("file_start", {"file": file_path})

                success = False
                updated_code = original_code
                
                rollback_node = None
                if rollback_graph:
                    rollback_node = rollback_graph.create_root(updated_code)
    
                decision = {}
                
                # 🔥 batch pre-processing
                if batch_executor and isinstance(fixes, list) and fixes:
                    try:
                        candidate = batch_executor.apply_batch(
                            updated_code,
                            fixes,
                            patch_engine,
                            safety_guard
                        )

                        if isinstance(candidate, str) and candidate != updated_code:
                            # 🔒 do not override main state yet (pre-decision phase)
                            updated_code = candidate
                    except Exception:
                        pass

                attempt = 0
                last_reason = None
                
                applied_fixes = fixes if isinstance(fixes, list) else []

                while attempt < self.MAX_RETRIES:
                    simulated_code = None
                    
                    # 🔥 simulation BEFORE decision
                    if parallel_simulator and hasattr(parallel_simulator, "simulate") and fixes:
                        fix_groups = fixes if all(isinstance(f, list) for f in fixes) else [fixes]

                        sim = parallel_simulator.simulate(
                            updated_code,
                            fix_groups,
                            patch_engine,
                            safety_guard,
                            diff_tracker
                        )
                        if sim and isinstance(sim, dict):
                            candidate_code = sim.get("code")
                            if isinstance(candidate_code, str):
                                simulated_code = candidate_code
                            else:
                                log_error("[Pipeline] Invalid simulation output type", request_id=request_id)     

                    if self.obs:
                        self.obs.record_attempt()
                    
                    # 🔥 refresh fixes after simulation (prevents stale decisions)
                    # if isinstance(updated_code, str):
                    #     fixes = fixes

                    # 🔹 Decision phase
                    if self.decision_engine and hasattr(self.decision_engine, "decide"):
                        decision = self.decision_engine.decide(
                            fixes,
                            error_context,
                            root_cause_extractor,
                            strategy_tree,
                            confidence_engine,
                            exploration_controller,
                            reinforcement_engine,
                            failure_memory
                        )

                        if not isinstance(decision, dict):
                            decision = {"selected_fixes": fixes}

                        applied_fixes = list(decision.get("selected_fixes", fixes)) if isinstance(decision.get("selected_fixes", fixes), list) else []

                        if not isinstance(applied_fixes, list):
                            applied_fixes = fixes if isinstance(fixes, list) else []
                    else:
                        decision = {"selected_fixes": fixes}
                    
                    execution_code = simulated_code if simulated_code else updated_code
                    
                    # 🔥 ensure fixes align with simulated code
                    if simulated_code and isinstance(fixes, list):
                        fixes = fixes

                    # 🔹 Execution phase
                    if not self.flow or not hasattr(self.flow, "execute") or not callable(getattr(self.flow, "execute", None)):
                        raise RuntimeError("[Pipeline] Invalid flow controller")

                    result = self.flow.execute(
                        file_path,
                        execution_code,
                        # updated_code,
                        decision,
                        planner,
                        patch_engine,
                        safety_guard,
                        diff_tracker,
                        validator,
                        sandbox,
                        tester,
                        semantic,
                        adaptive_validator,
                        version_manager,
                        request_id,

                        impact_analyzer=impact_analyzer,
                        semantic_diff_engine=semantic_diff_engine,
                        regression_detector=regression_detector,
                        differential_tester=differential_tester,
                        symbol_table=symbol_table,
                        consistency_validator=consistency_validator,
                        contract_validator=contract_validator,
                    )
                    
                    if semantic_diff_engine and isinstance(result, dict):
                        try:
                            before_code = execution_code
                            after_code = result.get("code")
                            if isinstance(after_code, str):
                                sem = semantic_diff_engine.analyze(before_code, after_code)
                                if sem.get("impact") == "high":
                                    result = {
                                        "success": False,
                                        "code": execution_code,
                                        "reason": "high_semantic_change"
                                    }
                        except Exception:
                            pass
                    
                    if not isinstance(result, dict):
                        log_error("[Pipeline] Invalid execution result", request_id=request_id)
                        result = {"success": False, "code": updated_code}

                    # 🔒 normalize execution result
                    if "success" not in result:
                        result["success"] = False

                    if "code" not in result:
                        result["code"] = updated_code
                    
                    if runtime_analyzer and isinstance(result, dict):
                        try:
                            sandbox_result = result.get("sandbox_result")
                            if isinstance(sandbox_result, dict):
                                analysis = runtime_analyzer.analyze(sandbox_result)
                                if not analysis.get("success", True):
                                    last_reason = analysis.get("error_type")
                        except Exception:
                            pass
    
                    if result.get("success"):
                        new_code = result.get("code")
                        if isinstance(new_code, str):
                            updated_code = new_code

                            # 🔥 safe refactor BEFORE rollback snapshot
                            if safe_refactor_engine:
                                try:
                                    updated_code = safe_refactor_engine.refactor(updated_code)
                                except Exception:
                                    pass

                            if rollback_graph and rollback_node:
                                rollback_node = rollback_graph.add_node(rollback_node, updated_code)
                        
                        success = True

                        # learning feedback
                        if reinforcement_engine:
                            for f in applied_fixes:
                                reinforcement_engine.reward({
                                    "fix": f,
                                    "strategy": decision.get("strategies", []),
                                    "error": error_context
                                })
                            
                        if exploration_controller:
                            exploration_controller.record(True)

                        break
                    
                    else:
                        # learning feedback
                        if reinforcement_engine:
                            for f in applied_fixes:
                                reinforcement_engine.penalize({
                                    "fix": f,
                                    "strategy": decision.get("strategies", []),
                                    "error": error_context
                                })

                        if failure_memory:
                            failure_memory.record(
                                error_context,
                                applied_fixes,
                                result.get("reason", "unknown_failure")
                            )                       

                        new_code = result.get("code")
                        if isinstance(new_code, str):
                            updated_code = new_code
                        last_reason = result.get("reason")
                        
                        attempt += 1
                        # 🔥 retry decision AFTER attempt
                        if retry_intelligence:
                            if not retry_intelligence.should_retry(attempt, last_reason):
                                break
                        else:
                            if attempt >= self.MAX_RETRIES:
                                break

                        if exploration_controller:
                            exploration_controller.record(False)
                            
                        if fix_deduplicator:
                            applied_fixes = decision.get("selected_fixes", fixes)
                            for f in applied_fixes:
                                fix_deduplicator.record(f, error_context)
    
                # 🔹 Write result
                if success:
                    if smart_test_generator:
                        try:
                            test_code = smart_test_generator.generate(file_path, updated_code)
                            if test_code and sandbox and hasattr(sandbox, "run_code"):
                                result = sandbox.run_code(test_code)
                                if isinstance(result, dict) and not result.get("success", True):
                                    log_error("[Pipeline] Generated test failed", request_id=request_id)
                        except Exception:
                            pass
                    
                    if callable(file_writer):
                        file_writer(file_path, updated_code)
                    else:
                        log_error("[Pipeline] Invalid file_writer", request_id=request_id)
                        failed.append(file_path)
                        continue
                    fixed.append(file_path)
                    
                    if self.obs:
                        self.obs.record_file(True)
                    log_info(f"[Pipeline] Fixed → {file_path}", request_id=request_id)
                else:
                    failed.append(file_path)
                    if self.obs:
                        self.obs.record_file(False)
                    log_error(f"[Pipeline] Failed → {file_path}", request_id=request_id)

                if pattern_generalizer and hasattr(pattern_generalizer, "generalize") and success:
                    pattern_generalizer.generalize(error_context, applied_fixes)
                        
                if strategy_learning_engine and isinstance(decision, dict):
                    root = decision.get("root_cause")
                    root_type = root.get("type") if isinstance(root, dict) else None

                    if hasattr(strategy_learning_engine, "record"):
                        strategies = decision.get("strategies", [])

                        for s in strategies:
                            strategy_learning_engine.record(
                                root_type,
                                s,
                                success
                            )

                if self.obs:
                    self.obs.log_event("file_end", {
                        "file": file_path,
                        "success": success
                    })

            except Exception as e:
                failed.append(file_path)
                log_error(f"[Pipeline] Crash → {str(e)[:200]}", request_id=request_id)

        summary = self.obs.summary() if self.obs and hasattr(self.obs, "summary") else {}

        log_info(f"[Pipeline Summary] {summary}", request_id=request_id)

        if self_improvement_loop and goal_generator:
            try:
                loaded_files = {}
                for fp in fixed:
                    if callable(file_loader) and isinstance(fp, str):
                        content = file_loader(fp)
                        if content is not None:
                            loaded_files[fp] = content
                            
                if self_improvement_loop and hasattr(self_improvement_loop, "run") and goal_generator:
                    self_improvement_loop.run(
                        project_path,
                        loaded_files,
                        goal_generator,
                        planner,
                        lambda plan, f, c: {"changed": False}
                    )
            except Exception:
                pass
    
        return {
            "fixed": fixed,
            "failed": failed,
            "metrics": summary
        }