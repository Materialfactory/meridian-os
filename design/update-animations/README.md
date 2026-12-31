# Update and install animations, for version 2.4

Not built into Meridian OS yet: this is the design. `animations.html` draws every moment of them, `render.js` makes pictures or a video:

    node render.js upd2 3,12 pic                 pictures of the update after 3 and 12 seconds
    node render.js upd2 0 0 1050 update.mp4      the update, 35 seconds at 30 pictures a second
    node render.js ins 0 0 1150 install.mp4      the install, 38 seconds

## What was decided
- **Crane screen**, while updating or installing: a crane lowers the right leg of the M and lifts it again, a brush paints the dot. Neither is ever finished; it starts over.
- Under it the three dots of the boot screen, the percent and what is being done.
- "Show code" at the bottom left is only text, without a box. It shows what is being done as plain text on the left, like subtitles: no window, normal words.
- **Gears screen**, after the restart: the whole background is turning gears, and a hammer and a brush are the dot of the M.
- Pressing Install does not install in a window: the desktop closes, the screen goes black and wakes up with the crane, then a real restart, then the gears.
- Nothing flashes.

## For building it
- Percent, status and code must come from the real work; the lines in `animations.html` are examples.
- Started from the USB stick, a real power-off would lose the answers given to the installer. So it only looks switched off until the install is done.
- If the crane screen cannot be shown, the work must go on without it. An error must always be visible.
- Ask to save open work before the desktop closes for an update.
- The first start after it should go to the gears without the boot screen and its sound.
- An update is done by the version that is installed, so the crane first shows when 2.4 updates to a later one. The gears can already come after the update to 2.4.
