"""CLI commands for the demo"""

import click

from kanban_tui.app import KanbanTui
from kanban_tui.constants import (
    DEMO_CONFIG_FILE,
    DEMO_DATABASE_FILE,
)
from kanban_tui.utils import create_demo_tasks, print_to_console


def _validate_web_port(ctx: click.Context, param: click.Parameter, web: bool) -> bool:
    if (
        ctx.get_parameter_source("port") is click.core.ParameterSource.COMMANDLINE
        and not web
    ):
        raise click.UsageError("--port can only be used together with --web")
    return web


@click.command()
@click.option("--clean", is_flag=True, default=False, help="Do not create dummy tasks")
@click.option(
    "--keep", is_flag=True, default=False, help="Do not delete db/config after closing"
)
@click.option(
    "--web",
    is_flag=True,
    default=False,
    help="Host app locally",
    callback=_validate_web_port,
)
@click.option(
    "--port", type=int, default=8000, show_default=True, help="Port for the web server"
)
@click.pass_obj
def demo(app: KanbanTui, clean: bool, keep: bool, web: bool, port: int):
    """
    Starts a demo app with temporary database and config
    """
    if web:
        try:
            from textual_serve.server import Server
        except ModuleNotFoundError:
            print_to_console("[yellow]textual-serve[/] dependency not found.")
            print_to_console(
                "Please install [yellow]kanban-tui\\[web][/] to add web support."
            )
            return

        command = "ktui demo"
        command += " --clean" if clean else ""
        command += " --keep" if keep else ""
        server = Server(command, port=port)
        server.serve()
    else:
        if not clean:
            create_demo_tasks(app)

        app.run()

    if not keep:
        DEMO_CONFIG_FILE.unlink(missing_ok=True)
        DEMO_DATABASE_FILE.unlink(missing_ok=True)
