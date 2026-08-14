# hass-control4

Fork of [lawtancool/hass-control4](https://github.com/lawtancool/hass-control4) with garage door cover support.

This custom integration for Home Assistant allows control of Control4 lights, locks (only locks that are relay-based in Control4), alarm control panels, door/window/motion sensors (as binary sensors), thermostats, pool/spa (climate + optional aux switches), fans, relay devices (as switches), blinds/shades (as covers, stateless open/close/stop), garage doors (`relaycontact_garagedoor_c4` as garage covers with open/close and closed-state from `RelayState`), and Composer **custom variables** and **macros** (buttons).

Garage doors that use the Control4 `relaycontact_garagedoor_c4` proxy are exposed as `cover` entities (`device_class: garage`). The same items continue to appear as `binary_sensor` garage-door entities; both are intentional.

See [BRANCHES.md](BRANCHES.md) for the `house` aggregate branch vs isolated `pr/*` upstream branches.

## Installation

First, add this repository as a [custom repository](https://www.hacs.xyz/docs/faq/custom_repositories/) in HACS (use this fork, not upstream).

Then, you can use the link below to install the integration through HACS:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=armedad&repository=hass-control4)

Once installed, follow the same setup instructions as the default integration: https://www.home-assistant.io/integrations/control4

### Climate presets (thermostats)

Control4 schedule activities (`SET_PRESET`, e.g. Home / Away / Night) and permanent hold are exposed together as Home Assistant `climate` preset modes:

- Configure the available schedule names under **Settings → Devices & services → Control4 → Configure** (`Climate schedule presets`, comma-separated). Default: `Night, Evening, Day, Home, Away, Off`
- Names must match Control4 exactly (spelling and casing)
- Choosing a schedule preset clears hold, then applies that activity
- Choosing `Hold` enables permanent hold on the current setpoints
- Legacy hold values `Permanent` / `Off` still work (`Permanent` → hold, `Off` → clear hold only)

### Alarm control panel

Arm types are discovered from Control4 (`arm_types` / `arm_states` capabilities and `C4SecurityPanel.get_arm_types()`). On first load, Stay/Away (and other common modes) are auto-mapped to Home Assistant arm home/away when options are still `(not set)`.

Use **Security System** (the partition with `PARTITION_STATE`) as the primary entity. The companion **Security Panel** UI item is disabled by default when it is not a usable partition.

Entity services:

- `control4.send_alarm_keystrokes` — virtual keypad keystrokes
- `control4.trigger_emergency` — Fire, Medical, Panic, or Police (when supported)

You can still adjust mode mapping under **Configure** on the Control4 integration entry.

### Pool / spa (Pentair IntelliCenter and similar)

Pool and spa are exposed as heat-only `climate` entities:

- Current water temperature
- Heat setpoint
- Heat on/off (`hvac_mode` heat / off)
- Pump on/off (`fan_mode` on / off)

#### Pool / spa auxiliaries

Auxiliary circuits are optional `switch` entities. Circuit **numbers** (1–5) match Control4 Auxiliary Control IDs; you assign a **friendly name** to each slot you want in Home Assistant.

**When this is needed.** Climates work without this. Aux switches only appear for slots you name.

**How to find your aux IDs (Control4).**

1. Open **Composer Pro** (dealer) or the **Control4 app / Navigator** pool controls.
2. Open the pool controller’s **Auxiliary** / circuit list.
3. Note the numeric ID next to each name (for example `2 = Pool Light`, `3 = Air Blower`, `4 = Spa Light`).

**How to configure in Home Assistant.**

1. **Settings → Devices & services**
2. Find **Control4** → overflow menu (**⋮**) → **Configure**
3. Fill **Pool aux 1–5 name** for circuits you want (leave blank for unused IDs), for example:
   - Aux 2 → `Pool Light`
   - Aux 3 → `Air Blower`
   - Aux 4 → `Spa Light`
4. **Submit** — the integration reloads.
5. Confirm the named switches appear on the Pentair / pool device.

**Troubleshooting.**

- Switch missing after save → that aux slot name was left blank, or reload still in progress; re-check **Configure**.
- Switch toggles but nothing happens → wrong aux ID for that circuit; rename/move the label to the correct slot.
- Climate works, lights don’t → expected until you name the matching aux slots.

### Custom variables and macros

All Composer **custom variables** (Variables agent) and **macros** (Macros agent) are discovered automatically on setup and reload.

- **Variables** → read-only entities by Composer type (WebSocket push):
  - **Number** / **Float** → `number`
  - **Boolean** → `switch`
  - **String** → `text`
  - **Device** → `select`
  - other types → `sensor`
- **Macros** → one `button` per macro (single press to run)

Entities are **disabled by default** so programming objects do not clutter automations or dashboards until you enable the ones you want under **Settings → Devices & services → Entities** (filter by the **Variables** or **Macros** device).

After adding or renaming variables/macros in Composer, call **`control4.reload_programming`** (or reload the Control4 integration) to pick up the new list.

**Services**

- `control4.execute_macro` — run a macro by name (`macro_name`)
- `control4.read_custom_variable` — read a variable by name (`variable_name`); returns `{ "value": ... }`
- `control4.reload_programming` — re-discover variables and macros from the director

**Testing**

Safe defaults for verifying the integration:

- Variable: enable **`DebugInt1`** under **Variables**
- Macro: enable **`Test`** under **Macros**, or:

```yaml
service: control4.execute_macro
data:
  macro_name: Test
```

## Disclaimer

This integration is essentially a newer version of the Control4 integration that is included in Home Assistant by default, and will receive new updates faster than the default integration.

This means, however, that this custom integration may not be as stable as the default integration, as the code has not gone through Home Assistant's review process and contains the newest, bleeding-edge features.

This integration is not affiliated with or endorsed by Control4.
