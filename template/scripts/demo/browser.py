"""Screenshots and recordings of the demo, with the installed Chrome or Chromium."""

import asyncio
from collections.abc import AsyncGenerator
import contextlib
import io
import itertools
import json
from pathlib import Path
import time

from PIL import Image
from playwright.async_api import (  # ty: ignore[import-not-found]
    Error,
    async_playwright,
)

from . import instance
from .client import Demo


class Page:
    """A page of the demo. `page` is the Playwright one, to click and to type.

    Find elements by role or text (`get_by_role`, `get_by_text`): they reach
    into the shadow DOM, and survive a change of layout.
    """

    def __init__(self, page, demo: Demo) -> None:
        self.page = page
        # The first load of a new instance is slow
        page.set_default_timeout(60_000)
        self.demo = demo

    async def go(self, path: str, text: str | None = None) -> None:
        """Open a page and wait until it shows a text."""
        await self.page.goto(self.demo.url + path)
        if text:
            await self.page.get_by_text(text).first.wait_for()
        await self.settle()

    async def settle(self, seconds: float = 3) -> None:
        """Let the cards, icons and animations finish."""
        await asyncio.sleep(seconds)

    async def save(self, name: str) -> None:
        path = self._path(f"{name}.png")
        await self.page.screenshot(path=path, animations="disabled")
        _report(path)

    @contextlib.asynccontextmanager
    async def record(self, name: str) -> AsyncGenerator[None]:
        """Save what happens in the block as an animated GIF, with a pointer on
        what is clicked. Nothing is saved if the block fails."""
        frames: list[tuple[float, bytes]] = []

        def keep(frame) -> None:
            frames.append((time.monotonic(), frame["data"]))

        screencast = self.page.screencast
        await screencast.start(on_frame=keep, size=self.page.viewport_size, quality=90)
        try:
            # No title of the action: it is in English whatever the language
            hidden = {"title": "display: none"}
            await screencast.show_actions(cursor="pointer", style=hidden)
            # Show the starting point before anything moves
            await asyncio.sleep(1)
            yield
            await asyncio.sleep(2)
            end = time.monotonic()
        finally:
            # A closed page must not hide why the block failed
            with contextlib.suppress(Error):
                await screencast.hide_actions()
                await screencast.stop()
        path = self._path(f"{name}.gif")
        await asyncio.to_thread(_write_gif, path, frames, end)
        _report(path)

    def _path(self, file: str) -> Path:
        path = instance.SHOTS / self.demo.lang / file
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


def _report(path: Path) -> None:
    size = path.stat().st_size
    warning = "  <- over 500 kB" if size > 500_000 else ""
    print(f"{path.relative_to(instance.ROOT)} ({size // 1000} kB){warning}")


def _write_gif(path: Path, frames: list[tuple[float, bytes]], end: float) -> None:
    """Write timed JPEG frames as a looping GIF, of at most 10 images a second."""
    if not frames:
        raise SystemExit(f"{path.name}: the browser sent no image")
    # The last image of each tenth of a second, on a fixed grid: the GIF lasts
    # as long as the recording
    start = frames[0][0]
    kept = {int((at - start) * 10): data for at, data in frames}
    ticks = [*kept, max(int((end - start) * 10), max(kept) + 1)]
    durations = [(after - tick) * 100 for tick, after in itertools.pairwise(ticks)]
    images = [Image.open(io.BytesIO(data)).convert("RGB") for data in kept.values()]
    # One palette for all, so that colours do not flicker. From every image, as
    # any may be the only one to show a colour; halved, to keep them in memory
    width, height = images[0].width // 2, images[0].height // 2
    sheet = Image.new("RGB", (width, height * len(images)))
    for index, image in enumerate(images):
        half = image.resize((width, height), Image.Resampling.NEAREST)
        sheet.paste(half, (0, height * index))
    palette = sheet.quantize(255)
    first, *others = [
        image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images
    ]
    first.save(path, save_all=True, append_images=others, duration=durations, loop=0)


async def _launch(playwright):
    try:
        return await playwright.chromium.launch(channel="chrome")
    except Exception:
        try:
            return await playwright.chromium.launch()
        except Exception as error:
            raise SystemExit(
                "No browser. Install Google Chrome, or run "
                f"`{instance.VENV}/bin/playwright install chromium`"
            ) from error


@contextlib.asynccontextmanager
async def browse(
    demo: Demo,
    width: int,
    height: int,
    scheme: str = "light",
    storage: dict[str, str] | None = None,
) -> AsyncGenerator[Page]:
    """Open a signed-in browser. `storage` presets strings of localStorage."""
    tokens = {
        **demo.tokens,
        "hassUrl": demo.url,
        "clientId": f"{demo.url}/",
        "expires": int(time.time() * 1000) + 1_700_000,
    }
    values = {
        "hassTokens": json.dumps(tokens),
        "selectedLanguage": json.dumps(demo.lang),
        **(storage or {}),
    }
    script = "".join(
        f"localStorage.setItem({json.dumps(key)}, {json.dumps(value)});"
        for key, value in values.items()
    )
    async with async_playwright() as playwright:
        browser = await _launch(playwright)
        context = await browser.new_context(
            viewport={"width": width, "height": height},
            color_scheme=scheme,
            locale=demo.lang,
            timezone_id="Europe/Paris",
        )
        await context.add_init_script(script)
        try:
            yield Page(await context.new_page(), demo)
        finally:
            await browser.close()
