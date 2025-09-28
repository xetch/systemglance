# SystemGlance Keyboard Shortcuts Reference

Quick reference for all keyboard shortcuts available in SystemGlance.

## Navigation

| Key | Action |
|-----|--------|
| `↑` / `k` | Scroll up |
| `↓` / `j` | Scroll down |
| `PgUp` | Page up |
| `PgDn` | Page down |
| `Home` | Go to top |
| `End` | Go to bottom |
| `Tab` | Next panel |
| `Shift+Tab` | Previous panel |

## General Controls

| Key | Action |
|-----|--------|
| `q` / `Q` / `Esc` | Quit application |
| `h` / `?` / `F1` | Show/hide help |
| `p` / `Space` | Pause/resume refresh |
| `r` / `F5` | Force refresh |

## Refresh Interval

| Key | Action |
|-----|--------|
| `+` / `=` | Increase interval by 0.5s |
| `-` / `_` | Decrease interval by 0.5s |
| `1` | Set interval to 1 second |
| `2` | Set interval to 2 seconds |
| `5` | Set interval to 5 seconds |

## Panel Toggles

| Key | Action |
|-----|--------|
| `c` | Toggle CPU panel |
| `m` | Toggle memory panel |
| `d` | Toggle disk panel |
| `n` | Toggle network panel |
| `s` | Toggle process panel |
| `a` | Toggle alerts panel |
| `i` | Toggle system info panel |

## Themes

| Key | Action |
|-----|--------|
| `t` | Cycle to next theme |
| `T` | Cycle to previous theme |
| `F2` | Open theme selector |

## Export

| Key | Action |
|-----|--------|
| `e` | Open export panel |
| `Ctrl+E` | Quick export to JSON |
| `Ctrl+S` | Quick export to CSV |

## Process Panel

When the process panel is focused:

| Key | Action |
|-----|--------|
| `c` | Sort by CPU usage |
| `m` | Sort by memory usage |
| `p` | Sort by PID |
| `n` | Sort by name |
| `Enter` | View process details |
| `k` | Kill selected process |

## Alerts Panel

When the alerts panel is focused:

| Key | Action |
|-----|--------|
| `Enter` | Acknowledge alert |
| `Delete` | Dismiss alert |
| `Ctrl+A` | Acknowledge all alerts |
| `Ctrl+D` | Dismiss all alerts |

## Mouse Support

If your terminal supports mouse input:

| Action | Effect |
|--------|--------|
| Click on panel | Focus panel |
| Scroll wheel | Scroll within panel |
| Double-click | Expand/collapse panel |
| Right-click | Context menu |

## Vim-Style Bindings

For users familiar with Vim:

| Key | Action |
|-----|--------|
| `j` | Move down |
| `k` | Move up |
| `gg` | Go to top |
| `G` | Go to bottom |
| `:q` | Quit |
| `/` | Search (in process list) |

## Notes

- Keys are case-sensitive where noted
- Some shortcuts may not be available in all terminal emulators
- Custom shortcuts can be configured in `~/.config/systemglance/keys.toml`
