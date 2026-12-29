"""The commands which talk to the demo, run in its environment."""

import argparse
import asyncio
import json
from pathlib import Path
import shutil
import sys
import time

import aiohttp

from . import instance, scenario
from .client import Demo, DemoError

# What a shot saves: a screenshot or a recording
_SUFFIXES = (".png", ".gif")


async def run(args: argparse.Namespace) -> None:
    async with aiohttp.ClientSession() as session:
        demo = Demo(session, scenario.PORT)
        if args.command != "start":
            _check_listener(demo.port)
        try:
            match args.command:
                case "start":
                    await _start(demo, args.debug)
                case "render":
                    await _render(demo, args.file)
                case "call":
                    await _call(demo, args.action, args.data, args.response)
                case "shots":
                    await _shots(demo, args.names, args.apply)
        except (DemoError, aiohttp.ClientError) as error:
            sys.exit(str(error))


def _check_listener(port: int) -> None:
    """Make sure that the demo is what answers: the account's password is public,
    and another Home Assistant on this port must not receive it."""
    pid = instance.running_pid()
    if pid is None or ("127.0.0.1", port) not in instance.listeners(pid):
        sys.exit(f"The demo does not listen on port {port}: `stop`, then `start`")


async def _start(demo: Demo, debug: bool) -> None:
    started = False
    if (pid := instance.running_pid()) is None:
        if demo.port == 8123:
            sys.exit("8123 is for your own Home Assistant: change PORT in scenario.py")
        if instance.port_in_use(demo.port):
            sys.exit(f"Port {demo.port} is taken: change PORT in scenario.py")
        if debug and instance.port_in_use(instance.DEBUG_PORT):
            sys.exit(f"Port {instance.DEBUG_PORT} is taken: is another demo debugged?")
        instance.write_config(demo.port, debug)
        pid = instance.launch()
        started = True
    elif debug and not instance.debugging():
        sys.exit("The demo runs without debugger: `stop`, then `start --debug`")
    try:
        await _wait(demo, pid)
        await demo.sign_in()
        # At once: an `http:` on trial is dropped after 5 minutes
        await _confirm_http(demo)
        await _wait_running(demo, pid)
        await _ignore_artefacts(demo)
        # The last thing of the house: the integration may need it
        await demo.wait_for("light.bathroom_mirror")
        await scenario.setup(demo)
        _check_exposure(pid)
    except BaseException:
        # Never leave behind a demo which was not checked
        if started:
            instance.stop()
        raise
    print(f"Ready: {demo.url} (user demo, password demo-password)")
    if debug:
        print(f"A debugger can attach to 127.0.0.1:{instance.DEBUG_PORT}")


def _check_exposure(pid: int) -> None:
    if found := instance.exposed(pid):
        instance.stop()
        sys.exit(f"Stopped: the demo was reachable from the network on {found}")


async def _wait(demo: Demo, pid: int) -> None:
    print("Waiting for Home Assistant (a first start takes minutes)", flush=True)
    deadline = time.monotonic() + 900
    while time.monotonic() < deadline:
        if not instance.alive(pid):
            sys.exit("Home Assistant stopped: `uv run python -m scripts.demo logs`")
        _check_exposure(pid)
        if ("127.0.0.1", demo.port) in instance.listeners(pid):
            try:
                async with demo.session.get(f"{demo.url}/manifest.json") as response:
                    if response.status == 200:
                        return
            except aiohttp.ClientError:
                pass
        await asyncio.sleep(2)
    instance.stop()
    sys.exit("Home Assistant did not answer: see the log, or try `reset`")


async def _wait_running(demo: Demo, pid: int) -> None:
    """Wait for the end of the start, during which pages may stay on "Loading":
    a first one installs packages."""
    try:
        async with asyncio.timeout(900):
            while True:
                if not instance.alive(pid):
                    raise DemoError("Home Assistant stopped: see the log")
                _check_exposure(pid)
                if (await demo.api("GET", "/api/config"))["state"] == "RUNNING":
                    return
                await asyncio.sleep(2)
    except TimeoutError:
        raise DemoError("Home Assistant did not finish starting: see the log") from None


async def _confirm_http(demo: Demo) -> None:
    """Confirm the `http:` setting, should Home Assistant still have it on trial.

    Normally it does not: see `_write_http_store` in instance.py.
    """
    try:
        await demo.ws("http/config/promote")
    except DemoError as error:
        # Already confirmed, or a version without this safeguard
        if not any(text in str(error) for text in ("No pending", "unknown_command")):
            raise


async def _ignore_artefacts(demo: Demo) -> None:
    """Hide the repairs which only come from the way the demo runs."""
    artefacts = {("homeassistant", "deprecated_method")}
    for issue in (await demo.ws("repairs/list_issues"))["issues"]:
        if (issue["domain"], issue["issue_id"]) in artefacts:
            await demo.ws(
                "repairs/ignore_issue",
                domain=issue["domain"],
                issue_id=issue["issue_id"],
                ignore=True,
            )


async def _render(demo: Demo, file: str) -> None:
    await demo.sign_in()
    if file == "-":
        text = await asyncio.to_thread(sys.stdin.read)
    else:
        text = await asyncio.to_thread(Path(file).read_text, encoding="utf-8")
    for template in text.split("\n---\n"):
        print(">>>", template.strip())
        print(await demo.request("POST", "/api/template", {"template": template}))


async def _call(demo: Demo, action: str, data: str, response: bool) -> None:
    await demo.sign_in()
    domain, _, name = action.partition(".")
    query = "?return_response" if response else ""
    path = f"/api/services/{domain}/{name}{query}"
    print(json.dumps(await demo.api("POST", path, json.loads(data)), indent=2))


async def _shots(demo: Demo, names: list[str], apply: bool) -> None:
    if unknown := set(names) - set(scenario.SHOTS):
        sys.exit(f"Unknown: {unknown}. Known: {', '.join(scenario.SHOTS)}")
    names = names or list(scenario.SHOTS)
    # docs/images/ is flat: two names would end in the same file
    if nested := [name for name in names if "/" in name]:
        sys.exit(f"No `/` in the name of a shot: {', '.join(nested)}")
    await demo.sign_in()
    try:
        for language in scenario.LANGUAGES:
            demo.lang = language
            await scenario.set_language(demo)
            for name in names:
                # So that `apply` copies only what this run made
                for suffix in _SUFFIXES:
                    old = instance.SHOTS / language / f"{name}{suffix}"
                    old.unlink(missing_ok=True)
                await scenario.SHOTS[name](demo)
    finally:
        # Leave the demo as it was, even after a failure
        if len(scenario.LANGUAGES) > 1:
            demo.lang = scenario.LANGUAGES[0]
            await scenario.set_language(demo)
    if apply:
        # Only what this run took: older images may still be there
        for language in scenario.LANGUAGES:
            docs = instance.ROOT / "docs"
            if (docs / language).is_dir():
                docs /= language
            images = docs / "images"
            images.mkdir(parents=True, exist_ok=True)
            for name in names:
                made = [
                    path
                    for suffix in _SUFFIXES
                    if (path := instance.SHOTS / language / f"{name}{suffix}").exists()
                ]
                if not made:
                    sys.exit(f"{name} saved no image of that name")
                for source in made:
                    target = images / source.name
                    shutil.copy(source, target)
                    print(f"-> {target.relative_to(instance.ROOT)}")
