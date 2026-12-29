# From a slowdown to evidence

A user needs to know what changed around an incident, even if the workload has returned to normal. BLACKBOX preserves selected measurements, links them by timestamp and reports gaps so the user can judge the evidence.

## Components and lifecycle

![Component diagram](architecture.svg)

1. The Python entry point opens the per-user database, prunes expired rows, binds a random loopback port and creates a random URL. The app starts paused. Browser mode opens the URL. The native entry point loads the same page in WebView2.
2. Start primes CPU counters, takes the first sample and wakes a monitor thread. The monitor schedules work with a monotonic clock. Storage uses Unix seconds and the browser formats local times. Readings in the same second replace each other.
3. A reentrant lock serializes shared database operations. Windows registry and event queries run outside the lock. A generation counter invalidates results from older sessions when the user pauses or clears. A failed sensor records its exception type for the dashboard.
4. The dashboard polls approximately every 3.5 seconds. On refresh it requests rows from its last timestamp inclusively, replacing that boundary sample. This also covers a same-second restart. The initial load includes all retained samples.
5. Closing the browser tab leaves the recorder running. Pause stops new capture. Clear stops recording and removes readings, events and inventory. Closing the native window exits the desktop process.

## Data flow and calculations

![Data flow diagram](data-flow.svg)

- CPU uses the change between readings. Network rate is the difference in total bytes sent and received divided by elapsed time and 1024. The first reading has no rate. Disk usage is occupied capacity on the home volume.
- The recorder sums resident bytes by process name, sorts them and keeps the ten largest groups. A process missing from the top ten cannot be assumed to have exited. Shared memory can count multiple times.
- Each metric needs 12 valid previous readings in a window of up to 60. For median m and MAD equal to median absolute distance from m, flag a rise when x − m ≥ max(floor, 4 × 1.4826 × MAD). Floors are 20 CPU percentage points, 8 RAM points and 1024 KiB/s. A sampling gap above 20 seconds resets the rolling history. The UI separately highlights gaps over 18 seconds.
- The local classifier uses word counts, equal class priors and add-one smoothing. Known words vote for slowdown, RAM, network, crash, startup or software. No recognized topic tokens yields a help prompt. Only the selected calculation reads the interval. No model generates commands.
- Windows inventory differences are timestamped at observation. Crash events use the Windows event timestamp. A scan reads at most 100 matching records. A paused period or missing sensor can leave gaps. No temporal match establishes causation.

## Storage contract

| SQLite table | Fields | Lifetime |
|---|---|---|
| samples | t primary key, data JSON containing cpu, ram, net, disk, apps | 1, 3 or 7 days |
| events | t and msg, unique pair | Same retention, newest 500 sent to UI |
| inventory | data JSON containing Software and Startup maps | Latest snapshot until replaced, cleared or pruned when no samples remain |
| prefs | days | Survives Clear history |

The database lives at ~/.p14blackbox/history.db and is unencrypted. Retention runs on launch, capture and retention changes. A paused session does not continuously purge old history.

## Trust boundaries

The HTTP handler checks the Host and random path. POST also checks Origin, action and timestamp bounds. The page policy blocks framing and limits connections to the same origin. These checks cannot protect against another program with access to the same account. Keep the URL and database private. Review names and print headers before sharing any PDF. Do not expose the loopback server through a tunnel.

## Distribution and updates

The release workflow runs on installer changes on main or manual dispatch. It builds the application with PyInstaller, exercises the packaged window, compiles Inno Setup and checks installation, startup shortcut creation and uninstall cleanup. GitHub Actions issues provenance for both binary downloads. The release uses the version in updates.py and checks installer.iss for a matching value.

The tray starts a separate thread for optional update checks. It requests the latest public release through the GitHub API with a ten-second timeout. Only stable numeric vMAJOR.MINOR.PATCH tags are accepted. A newer tag can open a fixed repository page after confirmation. No URL from release metadata is executed. The opt-in marker lives at ~/.p14blackbox/check-updates.

## Maintain the diagrams

Edit the Graphviz sources and regenerate from the project root.

```sh
dot -Tsvg docs/architecture.dot -o docs/architecture.svg
dot -Tsvg docs/data-flow.dot -o docs/data-flow.svg
```
