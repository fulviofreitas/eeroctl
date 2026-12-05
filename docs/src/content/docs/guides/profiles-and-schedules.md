---
title: Profiles and schedules
description: Group devices into profiles, pause a profile's internet access, set a bedtime schedule, and use Eero Plus app blocking, per-profile domain rules, and content filters with eeroctl.
---

A profile groups the devices that belong to one person, such as a child's tablet, phone, and console, so you can control them together. The [`eero profile`](/commands/profile/) commands create and manage profiles, pause them, and set schedules. App blocking and content filtering need an Eero Plus subscription.

Commands that act on one profile take a `PROFILE_IDENTIFIER`: the profile ID or its name. Quote names that contain spaces.

## List and inspect profiles

```bash
eero profile list
eero profile show "Kids"
```

[`eero profile list`](/commands/profile/#eero-profile-list) shows every profile with its device count and paused state. [`eero profile show`](/commands/profile/#eero-profile-show) shows one profile's devices, schedule, and content filters.

## Create, rename, and delete profiles

```bash
eero profile create "Kids"
eero profile rename "Kids" "Schoolkids"
```

- [`eero profile create`](/commands/profile/#eero-profile-create) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> is a low-risk write and doesn't prompt.
- [`eero profile rename`](/commands/profile/#eero-profile-rename) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> takes the profile and its new name.
- [`eero profile delete`](/commands/profile/#eero-profile-delete) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> asks you to type `DELETE`.

## Assign devices to a profile

[`eero profile devices set`](/commands/profile/#eero-profile-devices-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> sets the devices in a profile. Pass devices by ID, MAC address, or name:

```bash
eero profile devices set "Kids" "Kids Tablet" 00:00:5e:00:53:02
```

:::caution[Replaces the whole list]
`eero profile devices set` replaces the profile's devices with exactly the ones you pass. Devices you leave out are removed from the profile. To add one device, list the current devices with `eero profile show`, and pass all of them plus the new one.
:::

## Pause a profile

Pausing a profile stops internet access for every device in it.

```bash
eero profile pause "Kids"
eero profile unpause "Kids"
```

[`eero profile pause`](/commands/profile/#eero-profile-pause) and [`eero profile unpause`](/commands/profile/#eero-profile-unpause) are medium-risk writes, so they ask you to confirm.

:::note
`eero profile pause` accepts a `--duration` option, but the current release doesn't use it: the profile stays paused until you run `eero profile unpause`. To pause for a fixed time, schedule the `unpause` command, for example with `at` or cron.
:::

## Set a bedtime schedule

[`eero profile schedule set`](/commands/profile/#eero-profile-schedule-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> manages one schedule entry named "Bedtime" that blocks internet access between two times:

```bash
eero profile schedule set "Kids" --start 21:00 --end 07:00
eero profile schedule set "Kids" --start 22:00 --end 06:30 --days mon,tue,wed,thu,fri
```

- `--start` and `--end` are required, in 24-hour `HH:MM` format.
- `--days` takes a comma-separated list of full day names or three-letter abbreviations, in any case. It defaults to every day.
- If the profile has no Bedtime entry, eeroctl creates one. If it has one with different times or days, eeroctl changes it. If it already matches, eeroctl makes no change.

### Manage schedule entries

A profile can have several schedule entries, for example ones created in the Eero app. Show them, with their IDs:

```bash
eero profile schedule show "Kids"
```

| Task | Command |
| --- | --- |
| Change one entry; only the options you pass change | [`eero profile schedule update "Kids" SCHEDULE_ID --start 20:30`](/commands/profile/#eero-profile-schedule-update) |
| Turn one entry off or on | `eero profile schedule update "Kids" SCHEDULE_ID --disable` |
| Delete one entry | [`eero profile schedule delete "Kids" SCHEDULE_ID`](/commands/profile/#eero-profile-schedule-delete) |
| Delete every entry | [`eero profile schedule clear "Kids"`](/commands/profile/#eero-profile-schedule-clear) |

`eero profile schedule update` also accepts `--name`, `--end`, `--days`, and `--enable`. It reads the entry, merges your changes, and writes the whole entry back, so a change someone makes in the Eero app at the same moment can be overwritten. Check the result with `eero profile schedule show`.

## Block apps (Eero Plus)

[`eero profile apps`](/commands/profile/#eero-profile-apps-list) commands block and unblock applications for a profile:

```bash
eero profile apps list "Kids"
eero profile apps block "Kids" APP-ID ANOTHER-APP-ID
eero profile apps unblock "Kids" APP-ID
```

Pass app identifiers as the Eero API names them; `eero profile apps list` shows the profile's current blocked apps.

## Allow or block domains (Eero Plus)

[`eero profile dns block`](/commands/profile/#eero-profile-dns-block) and [`eero profile dns allow`](/commands/profile/#eero-profile-dns-allow) add a domain to a profile's block or allow list:

```bash
eero profile dns block "Kids" example.com
eero profile dns allow "Kids" example.org
```

Pass `--delete` to remove the domain from the list, or `--override` to replace an existing entry of the opposite kind for that domain.

## Content filters (Eero Plus)

Show a profile's content-category filters, and turn them on or off with [`eero profile dns filters set`](/commands/profile/#eero-profile-dns-filters-set):

```bash
eero profile dns filters show "Kids"
eero profile dns filters set "Kids" --enable safe_search_enabled --enable block_violent_content
eero profile dns filters set "Kids" --disable block_social_content
```

`--enable` and `--disable` can be repeated. eeroctl reads the current filters first and sends only the flags that differ. The flags are:

`block_gaming_content`, `block_illegal_content`, `block_messaging_content`, `block_pornographic_content`, `block_shopping_content`, `block_social_content`, `block_streaming_content`, `block_violent_content`, `safe_search_enabled`, and `youtube_restricted`.

:::caution[Filters need DNS policies turned on]
Content filters apply only while the network's DNS-policy feature is enabled. When it's off, the API accepts the change but applies nothing. eeroctl reads the filters back after the write and exits with code 6 if a flag didn't change.
:::

## Related pages

- [`eero profile` command reference](/commands/profile/)
- [Devices](/guides/devices/)
- [Usage and activity](/guides/usage-and-activity/): activity and data usage per profile
