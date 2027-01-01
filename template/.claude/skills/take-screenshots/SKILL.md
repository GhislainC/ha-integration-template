---
name: take-screenshots
description: Take or update the screenshots and short GIF recordings of the documentation, the README or a pull request, from the demo instance. Use when the interface changes, when a page needs an image or an animation of what the user does, or when a pull request with a visible change needs screenshots.
---

# Take screenshots

Always from the demo instance, never from a real installation: no personal names,
addresses or devices.

```shell
uv run python -m scripts.demo start
uv run python -m scripts.demo shots            # all, into .demo/shots/<language>/
uv run python -m scripts.demo shots NAME       # one
uv run python -m scripts.demo shots --apply    # also copy them into docs/
uv run python -m scripts.demo stop
```

Take them on the Home Assistant of `uv.lock`, the default: the scenario may not
fit the interface of another version.

It uses the installed Google Chrome, else the Chromium of Playwright
(`.demo/venv/bin/playwright install chromium`).

**Look at every image** before using it: a loading spinner, an error toast or a
cut-off dialog is easy to miss. Apply only the images which changed for a reason:
dates and versions differ at each run.

## Add an image

In `scripts/demo/scenario.py`, write a function and add it to `SHOTS`:

```python
async def dashboard(demo: Demo) -> None:
    await demo.dashboard("demo", "Demo", [{"type": "markdown", "content": "Hi"}])
    async with browse(demo, 600, 400) as page:
        await page.go("/demo/0", "Hi")   # waits for this text
        await page.save("dashboard")
```

- Click and fill by role or text (`page.page.get_by_role(...)`), never at
  coordinates.
- Choose the smallest window which shows the subject, so that the text stays
  readable in the documentation.
- Give one function per image, and set up in it what it shows.
- For an automation which only one image needs, use
  `async with demo.automation("name", config):`, which deletes it even when the
  screenshot fails.

## Record a short demo

A GIF shows what a user does and what happens: use one when the effect is the
point. For anything which a still image shows, use an image, which is lighter and
can be read at leisure.

A recording is made like an image, and added to `SHOTS` the same way. Give
`record` the name it has in `SHOTS`:

```python
async def toggle(demo: Demo) -> None:
    light = "light.kitchen_ceiling"
    await demo.api("POST", "/api/services/light/turn_off", {"entity_id": light})
    await demo.dashboard("demo-toggle", "Demo", [{"type": "tile", "entity": light}])
    async with browse(demo, 500, 200) as page:
        await page.go("/demo-toggle/0", "Kitchen ceiling")
        async with page.record("toggle"):
            await page.page.locator("ha-tile-icon").click()
            await page.settle(1)  # time to see the effect
```

- Set up the starting state in the function, before `record`, so that each run
  records the same thing.
- Open the page before `record`: loading is not part of the demo.
- One action and its effect, in 5 to 10 seconds, in a small window, of even
  width and height.
- `page.settle()` between two steps, so that the reader can follow. Type with
  `press_sequentially(text, delay=100)`, as `fill` shows the text at once.
- Watch the whole recording before using it.

## In the documentation

- The file goes in `docs/images/`, or `docs/<language>/images/`, under 500 kB,
  one image per language.
- Give it an alternative text which says what it shows.
- Write the steps of a recording in the text too: a GIF cannot be paused, and its
  alternative text is too short for them.
- Build the documentation in strict mode: it fails on a missing image.
- An image of the README needs a full `https://raw.githubusercontent.com/…` URL,
  which the Marketplace can display.

## In a pull request

Do not commit the images of a pull request. Take them, then give the person the
files to drop into the description on GitHub. An agent never invents a
screenshot: if one is missing, say so.
