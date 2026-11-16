# The timeline and the vertical timelines

Open this before touching `.tlx`, the timeline page, a mini timeline, or a spells timeline on a profile.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**The timeline is one component at two scales.** `.tlx` in `static/ifma.css`
serves the `/timeline` page, the dashboard widget and the championship
hub; `timeline_model()` in `app.py` builds the data for all three, and
`mini_timeline()` in `_components.html` is the shrunk variant. Compact
and exploded are the SAME markup at two values of `--yw`, the pixels per
year: every child is positioned in year fractions (a season starting in
Q3 of year 4 is at `x: 3.5`), so the mode change is one width and
nothing is rebuilt. Do not add a second component for a third placement.

The line does both colour jobs. Its background is one server-built
gradient carrying every era boundary as a plateau and a crossfade, so
the colour turns over where the era does; exploded, the same element
drops to 20% and becomes the wash that links that series' seasons. There
are no era-band elements, and adding some would mean two things to keep
in step.

A bar carries no logo and no title - it is a band of colour, muted in
the overview so six eras across one line read as a history rather than
a heat map. The series is named once, in a sticky label at the left of
its lane. The scale sits above the lanes, and the year rules are drawn
several times heavier than the quarter ticks inside them, because the
year is the structure and the quarter is a subdivision.

The two lenses are "Overview" (one line per championship) and "Seasons"
(one block per season, which is also what the hub embeds). Pointing at
a season in the Seasons lens draws a tether out of the block and lands
a card at the end of it: the series' identity over the season's own
picture, the hand-written `season.summary`, and the top three of both
standings. The tether is the point - a panel that merely appears nearby
does not say which block it belongs to. Card and tether are positioned
in VIEWPORT coordinates, not stage coordinates: the stage is taller
than the window and scrolls in two directions, and stage-relative maths
put the card off the top of the screen at some scroll positions.

**A class removed and added back in one task produces no transition.**
The browser computes style once, at the end of the task, and never sees
the intermediate state - so swapping the season card from one block to
the next by calling hide() then show() made it snap, and looked like
the card simply had no animation. Anything that replaces a visible
element with a different one has to let the first state be painted:
fade out, then show the next on a timer.

**The lens zooms about the pointer, not the centre of the frame.** In
the overview the whole span fits, so the middle of the frame is the
middle of HISTORY and every switch to Seasons landed on year ten. The
last pointer position over the track is kept in years and restored to
the same screen offset; with no pointer it goes to the latest year.

**Measure a moving element with offsetWidth, not a bounding rect.**
The season card carries a `scale(.93)` while it arrives, and
`getBoundingClientRect()` reports the *transformed* box - so aiming the
tether at a rect-derived corner aimed at a card 23px narrower than the
one that settles, which tilted the line off 45 degrees and buried its
end deep inside the card. `offsetWidth`/`offsetHeight` are layout
values and ignore transforms.

And when checking an animation in a browser pane, confirm it with a
screenshot. A hidden pane is not rendered, and Chrome suspends style
updates for a page it is not painting: transitions freeze at their
start values and `getComputedStyle` reports opacity 0 and the entry
transform forever. Geometry probes (inline styles, bounding rects) stay
valid; timing probes do not.

**The telescope is scripted, not a CSS class.** It was a class plus a
`setTimeout` whose handle was never kept, so switching lens twice
quickly let the FIRST switch's timer fire during the SECOND switch's
animation and strip the class off it - and because the animation was
declared `both`, losing the class mid-flight froze the track at
whatever keyframe it had reached. It runs through `element.animate()`
now and every switch cancels what is still running: a cancelled
Animation reverts its element to that element's own style immediately,
so there is no fill to leave behind and no timer to go stale. Verified
by clicking the toggle fourteen times at 40ms - far faster than the
520ms animation - and asserting the track settles to `transform: none`,
`filter: none`, `opacity: 1`. Any animation added here should follow
the same rule; a class plus a timer cannot survive being interrupted.

Lane order is league level, then more seasons, then the later-ending
series, then the name — then greedy first-fit, so two series that never
overlap share a lane. "Four layers by default, taller if there are
more" is the divisor `clamp(2, var(--lanes), 4)`: up to four lanes the
stack divides the stage, past four it stops growing so the stack runs
taller than the window instead of squashing.

A colour held in a custom property does **not** transition unless the
property is registered with `@property`. The wallpaper's aurora moves
between a championship's colour and an era's; without the three
`@property --w1/2/3` declarations it snaps. The aurora is also authored
at half size and scaled up, so an animated 30px blur rasterises a
quarter of the viewport's pixels.

**A vertical timeline shows spells, not seasons, and never mixes
championships.** `timeline_lanes(rows, keyfn)` collapses consecutive
seasons that share a key into one dot carrying a season range, and
splits the result into one lane per championship; the lanes render side
by side through the `lane_open` / `lane_head` / `lane_close` / `span`
macros in `_components.html`, so all five timelines read identically.
Only a *run* of consecutive seasons collapses — a team a driver left and
returned to is two spells, and should look like two. The line and its
dots take the lane's league colour, an item overrides `--lane` with its
own livery where it has one, and a finished spell is a hollow ring
rather than a grey dot so the thread still reads as one line.

Two traps, both of which shipped once. A dict key named `items` comes
back from Jinja as `dict.items`, the method, because attributes resolve
before keys — hence `stints`. And never emit `--lane: {{ x or '' }}`: an
empty custom property is *set*, so `var(--lane, fallback)` yields nothing
instead of the fallback and the dot disappears. Wrap it in an `{% if %}`.

The same rule applies past timelines: any list that would interleave
championships gets a `<tr class="grp">` heading per championship instead
(see the staff profile's Seasons in Post). Tables with `data-reorder` are
the exception — the stored order re-appends rows and would scramble the
headings — and they carry a Championship column already.
