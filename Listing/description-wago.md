**Find the addon behind the stutter.**

Something updated and now the game hitches? Instead of disabling addons one by one, Laggy Addon
Detector watches every addon live with the game's own addon profiler. It tells you which addon
made each slow frame, and when and where it happened.

One download for **Retail** and **WoW Forever**. No other addons needed.

![What each part of the addon shows](https://cdn.wago.io/gallery/wvmcyh84IPf2dgq6u643l2jUchcbhrbiP75GHsDJ.png)

## Highlights

- **Slow frames, with the culprit.** Logged in the background: the addon behind each one, how long
  the frame took, the zone or key level, the boss, and whether you were in combat. Kept across
  reloads, so a hitch in a boss fight can be looked up after the fight.
- **Live CPU per addon:** right now, since reload, in boss fights and at its peak, plus each
  addon's share of the frame.
- **Memory growth, not just size.** A big addon that sits still costs nothing; memory that grows
  fast makes the garbage collector run, and that's what stutters.
- **A logo that means something.** On the minimap and in the window its trace runs calm, and spikes
  when a slow frame is logged. You can switch the motion off.
- **Test without it.** Open any addon for its full breakdown, then disable it for the next reload
  from the same place to see if the stutter goes away.
- **Measure from now** for a single pull or key.
- **On-screen stats (optional):** frame rate, latency, addons' CPU and slow frames, anywhere on
  screen. Off by default.
- **Quiet and light.** Nothing in chat at login unless something is wrong. With nothing open it
  reads one number every two seconds.
- **A tool, not a theme.** A plain, readable window with small icons. No class colours and no skins;
  the only colour marks a number over a limit you set, and you can turn that off too.

## How to use

- `/lad`, or click the minimap button: the window. Click an addon for its full breakdown.
- Hover the minimap button: the busiest addons right now and the latest slow frame.
- `/lad stats`: on-screen stats. `/lad help`: every command.
- Settings: Options → AddOns → Laggy Addon Detector.

## Good to know

The numbers come from the game's own profiler, the same ones its AddOns list shows. It measures
addon code only, never Blizzard's own interface, and it starts over on every reload.

Issues and ideas: [github.com/powercover/LaggyAddonDetector/issues](https://github.com/powercover/LaggyAddonDetector/issues)
