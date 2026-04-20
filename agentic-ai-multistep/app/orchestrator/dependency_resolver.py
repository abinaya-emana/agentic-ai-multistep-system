def all_dependencies_done(step: dict, completed_steps: set) -> bool:
    return all(dep in completed_steps for dep in step.get("depends_on", []))