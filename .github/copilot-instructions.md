# Microsoft Agent Framework Sandbox - Copilot Instructions

## Architecture Overview

This is a sandbox project for experimenting with the **Microsoft Agent Framework**, a Python framework for building AI agents and workflows. The project demonstrates three main patterns:

1. **Chat Agents** - Direct LLM interactions with tools and middleware
2. **Function-based Workflows** - Executor functions connected via WorkflowBuilder
3. **Agent-based Workflows** - Azure AI agents orchestrated as workflow executors

## Key Components

### Infrastructure Layer (`infra/`)
- `azure_client.py` - Singleton AzureOpenAIResponsesClient for chat agents
- `ai_project.py` - Factory for Azure AI agents with proper async context management using AsyncExitStack

### Agent Examples (`agents/`)
- `weather_agent_azure/` - Demonstrates chat agent with tools, middleware, and security filtering
- `workflow_quick_start/` - Simple function executor workflow (uppercase → reverse)
- `workflow_fanout_example/` - Parallel processing with fan-out/fan-in pattern
- `workflow_with_agents_writer/` - Azure AI agents in workflow (Writer → Reviewer chain)

## Critical Async Patterns

**NEVER call `asyncio.run()` at module level** - This causes "cannot be called from a running event loop" errors when modules are imported from async contexts. Instead:

```python
# ❌ Problematic - causes runtime errors
workflow = asyncio.run(build_workflow())

# ✅ Correct - lazy initialization
_workflow = None
async def get_workflow():
    global _workflow
    if _workflow is None:
        _workflow = await build_workflow()
    return _workflow
```

### Azure AI Agent Context Management
Always use `create_azure_ai_agent()` from `infra/ai_project.py` which properly manages AsyncExitStack for credentials and client cleanup:

```python
async def build_workflow():
    agent, close = await create_azure_ai_agent()
    try:
        writer = await agent(name="Writer", instructions="...")
        reviewer = await agent(name="Reviewer", instructions="...")
        return WorkflowBuilder().set_start_executor(writer).add_edge(writer, reviewer).build()
    finally:
        await close()  # Critical: cleanup resources
```

## Development Workflow

Always use uv to manage dependencies and run the application:

Refer to the documentation at https://docs.astral.sh/uv/guides/projects/ for setup and usage instructions.

### Adding Dependencies
```bash
uv add <package-name>  # Adds package to uv environment
```

### Running the Application
```bash
uv run --prerelease=allow .\main.py  # Starts DevUI server with chat agents
```

### Agent Framework Patterns
- **Executors**: Use `@executor(id="name")` decorator for workflow functions
- **Middleware**: Chain functions for chat (`@chat_middleware`) and function (`@function_middleware`) processing
- **Tools**: Regular Python functions with type annotations for LLM function calling
- **Workflows**: Connect executors using `WorkflowBuilder().add_edge()` or `add_fan_out_edges()`

## Project Conventions

### File Organization
- Each agent/workflow in separate directory with `__init__.py` exporting main objects
- Infrastructure utilities in `infra/` package
- Main entry point imports from `agents/` and `infra/`

### Naming Patterns
- Agent instances: lowercase with descriptive names (`weather_agent`, `haiku_bot`)
- Executor IDs: snake_case matching function names
- Workflow modules: export `workflow` object directly

### Error Handling
- Middleware can terminate execution by setting `context.terminate = True`
- Async context managers (AsyncExitStack) ensure proper resource cleanup
- Type annotations required for function tools and executor parameters

The DevUI (`agent_framework.devui.serve`) provides a web interface for testing agents and workflows interactively.

## Directory Structure

For your agents to be discovered by the DevUI, they must be organized in a directory structure like below. Each agent/workflow must have an `__init__.py` that exports the required variable (`agent` or `workflow`).

**Note**: `.env` files are optional but will be automatically loaded if present in the agent/workflow directory or parent entities directory. Use them to store API keys, configuration variables, and other environment-specific settings.

```
agents/
├── weather_agent/
│   ├── __init__.py      # Must export: agent = ChatAgent(...)
│   ├── agent.py
│   └── .env             # Optional: API keys, config vars
├── my_workflow/
│   ├── __init__.py      # Must export: workflow = WorkflowBuilder()...
│   ├── workflow.py
│   └── .env             # Optional: environment variables
└── .env                 # Optional: shared environment variables
```
