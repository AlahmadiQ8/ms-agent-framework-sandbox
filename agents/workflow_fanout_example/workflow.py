# Copyright (c) Microsoft. All rights reserved.

import asyncio
import random

from agent_framework import Executor, WorkflowBuilder, WorkflowContext, WorkflowOutputEvent, executor, handler
from typing_extensions import Never

"""
Sample: Concurrent fan out and fan in with two different tasks that output results of different types.

Purpose:
Show how to construct a parallel branch pattern in workflows. Demonstrate:
- Fan out by targeting multiple executors from one dispatcher.
- Fan in by collecting a list of results from the executors.
- Simple tracing using AgentRunEvent to observe execution order and progress.

Prerequisites:
- Familiarity with WorkflowBuilder, executors, edges, events, and streaming runs.
"""

@executor(id="dispatcher")
async def dispatch(numbers_str: str, ctx: WorkflowContext[list[int]]) -> None:
#     """Dispatch the input list of integers to multiple executors."""

    # Parse the input string into a list of integers
    numbers = [int(num.strip()) for num in numbers_str.split(",") if num.strip().isdigit()]

    if not numbers:
        raise RuntimeError("Input must be a valid list of integers.")

    await ctx.send_message(numbers)

@executor(id="average")
async def average(numbers: list[int], ctx: WorkflowContext[float]):
    """Calculate the average of a list of integers."""
    average: float = sum(numbers) / len(numbers)
    await ctx.send_message(average)

@executor(id="summation")
async def summation(numbers: list[int], ctx: WorkflowContext[int]):
    """Calculate the sum of a list of integers."""
    total: int = sum(numbers)
    await ctx.send_message(total)

@executor(id="aggregator")
async def aggregator(results: list[int | float], ctx: WorkflowContext[Never, list[int | float]]):
    """
    Aggregate the results from the different tasks and yield the final output.
    Receive the results from the source executors.

    The framework will automatically collect messages from the source executors
    and deliver them as a list.

    Args:
        results (list[int | float]): execution results from upstream executors.
            The type annotation must be a list of union types that the upstream
            executors will produce.
        ctx (WorkflowContext[Never, list[int | float]]): A workflow context that can yield the final output.
    """
    await ctx.yield_output(results)


workflow = (
    WorkflowBuilder()
    .set_start_executor(dispatch)
    .add_fan_out_edges(dispatch, [average, summation])
    .add_fan_in_edges([average, summation], aggregator)
    .build()
)