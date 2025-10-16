from langchain_core.messages.ai import AIMessage
from langchain_core.messages.human import HumanMessage
from langchain_core.messages.tool import ToolMessage
from langchain_core.runnables.config import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from app.services.safety_classifier.models import GuardrailState

console = Console()

EXIT_COMMANDS = {"quit", "exit", "q"}


def print_message(text: str, style: str = ""):
    console.print(f"{style}{text}" if style else text)


def print_task(task: str):
    print_message(f"\n[bold yellow]Task:[/bold yellow] {task}")


def print_step(message: str):
    print_message(f"[dim]→[/dim] {message}")


def print_error(message: str):
    print_message(f"[red]✗[/red] {message}")


def get_user_input() -> str:
    return Prompt.ask(
        f"[bold cyan]Enter task[/bold cyan] (or {', '.join(list(EXIT_COMMANDS))} to exit)"
    )


def get_yes_no_confirmation(prompt: str, default_no: bool = True) -> bool:
    default_text = "N" if default_no else "Y"
    choices = r"\[Y/N]" if not default_no else r"\[y/N]"

    response = Prompt.ask(
        f"{prompt} {choices}", default=default_text, show_default=False
    )

    return response.strip().lower() in {"y", "yes"}


def handle_interrupt(interrupt_value: dict) -> str:
    console.print()
    console.print(
        Panel.fit(
            "[bold yellow]⚠️  Human Assistance Required[/bold yellow]",
            border_style="yellow",
        )
    )

    interrupt_type = None
    if isinstance(interrupt_value, dict):
        interrupt_type = interrupt_value.get("interrupt_type")

        if "query" in interrupt_value:
            print_message(
                f"[bold cyan]Query:[/bold cyan] {interrupt_value['query']}"
            )
        else:
            for key, value in interrupt_value.items():
                if key not in ["interrupt_type", "action_type", "action_desc"]:
                    print_message(f"[cyan]{key}:[/cyan] {value}")
    else:
        print_message(f"[cyan]Request:[/cyan] {interrupt_value}")

    console.print()

    if interrupt_type == "critical_action_confirmation":
        confirmed = get_yes_no_confirmation(
            "[bold cyan]Proceed?[/bold cyan]", default_no=True
        )
        return "yes" if confirmed else "no"
    else:
        return Prompt.ask("[bold cyan]Your response[/bold cyan]")


def process_message(message):
    match message:
        case AIMessage():
            if message.content:
                print_message(
                    f"[bold green]AI Response:[/bold green] {message.content}"
                )
        case ToolMessage():
            if message.name:
                print_message(
                    f"[bold blue]Tool Name:[/bold blue] {message.name}"
                )
        case HumanMessage():
            print_message(f"[bold gray]User:[/bold gray] {message.content}")
        case _:
            print_message(f"Other message type: {type(message)}")


def check_interrupts(agent, config):
    state = agent.get_state(config)
    if not state.tasks:
        return None

    for task in state.tasks:
        if hasattr(task, "interrupts") and task.interrupts:
            return task.interrupts[0]
    return None


async def run_cli(agent: CompiledStateGraph):
    config: RunnableConfig = {"configurable": {"thread_id": "1"}}

    while True:
        try:
            task = get_user_input()

            if task.lower() in EXIT_COMMANDS:
                print_message("[dim]Goodbye![/dim]")
                break

            if not task.strip():
                continue

            try:
                await stream_agent_execution(agent, task, config)
            except Exception as e:
                print_error(f"Error executing task: {str(e)}")
                import traceback

                print_message(f"[dim]{traceback.format_exc()}[/dim]")

        except Exception as e:
            print_error(f"Unexpected error: {str(e)}")


async def stream_agent_execution(
    agent: CompiledStateGraph,
    user_input: str | Command,
    config: RunnableConfig,
):
    input_data = (
        user_input
        if isinstance(user_input, Command)
        else {
            "messages": [{"role": "user", "content": user_input}],
            "guardrail_state": GuardrailState(),
        }
    )

    while True:
        async for event in agent.astream(input_data, config=config):
            for value in event.values():
                if "messages" in value and value["messages"]:
                    process_message(value["messages"][-1])

        interrupt = check_interrupts(agent, config)
        if interrupt:
            human_response = handle_interrupt(interrupt.value)
            input_data = Command(resume={"data": human_response})
            print_message("\n[dim]Resuming execution...[/dim]\n")
            continue

        state = agent.get_state(config)
        if state.next:
            print_message(
                "\n[yellow]⚠[/yellow] Execution paused. Use resume if needed."
            )
            break

        break
