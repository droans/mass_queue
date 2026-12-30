<div align="center">

[![GitHub Release][release-shield]][release]
[![Beta][beta-shield]][beta]
[![HACS][hacs-badge-shield]][hacs-badge]

[![Maintainer][maintainer-shield]][maintainer]
[![GitHub Activity][activity-shield]][activity]
[![License][license-shield]][license]

</div>

[release-shield]: https://img.shields.io/github/release/droans/mass_queue.svg?style=for-the-badge
[release]: https://github.com/droans/mass_queue/releases
[license-shield]: https://img.shields.io/github/license/droans/mass_queue.svg?style=for-the-badge
[license]: LICENSE
[hacs-badge-shield]: https://img.shields.io/badge/HACS-Default-blue.svg?style=for-the-badge
[hacs-badge]: https://github.com/hacs/default
[maintainer-shield]: https://img.shields.io/badge/maintainer-droans-blue.svg?style=for-the-badge
[maintainer]: https://github.com/droans
[activity-shield]: https://img.shields.io/github/last-commit/droans/mass_queue?style=for-the-badge
[activity]: https://github.com/droans/mass_card/commits/main
[beta-shield]: https://img.shields.io/github/v/release/droans/mass_queue?include_prereleases&style=for-the-badge&filter=*b*&label=Pre-Release
[beta]: https://github.com/droans/mass_queue/releases

# Music Assistant Queue Actions

Adds new actions to control player queues for Music Assistant

Designed to work with [Music Assistant Player Card](https://github.com/droans/mass-player-card)

[![My Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?repository=mass_queue&owner=droans&category=Integration)

## New actions:

The response schemas for all new actions and WebSocket commands can be found at [docs/response_schemas.md](docs/response_schemas.md)

---

<details>
<summary>Queue Actions</summary>

`mass_queue.get_queue_items`: Returns the items (songs, podcast episods, etc.) within a queue

| Parameter       | Type | Required | Default                     | Description                                                                                                                                                      |
|-----------------|------|----------|-----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `entity`        | str  | Yes      | n/a                         | Music Assistant player entity                                                                                                                                    |
| `limit`         | int  | No       | 500                         | Number of items in queue to return                                                                                                                               |
| `offset`        | int  | No       | n/a                         | Location in queue to start where zero equals the first item in queue, not the current item. By default, will start with five items before actively playing item. |
| `limit_before`  | int  | No       | 5                           | Number of items to pull before current active item in queue.                                                                                                     |
| `limit_after`   | int  | No       | 100                         | Number of items to pull after current active item in queue.                                                                                                      |
| `image_size`    | str  | No       | default                     | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`.                                         |

Example Output:
```yaml
media_player.music_assistant_speaker:
  - queue_item_id: f62a98bb794447e28e8400367cf0b68a
    media_title: Summer Friends (feat. Jeremih & Francis & The Lights)
    media_album_name: Coloring Book
    media_artist: Chance the Rapper, Jeremih, Francis and the Lights
    media_content_id: tidal://track/60920018
    media_image: https://resources.tidal.com/images/1d765014/8be5/4f60/a657/bce7eee1ef8b/750x750.jpg
  - queue_item_id: a6272438f57843808d891c59fec4c8bf
    media_title: Fireflies
    media_album_name: Ocean Eyes
    media_artist: Owl City
    media_content_id: tidal://track/3140991
    media_image: https://resources.tidal.com/images/76b92beb/399c/4983/9b91/0eef89c796e1/750x750.jpg
  ...
```

`mass_queue.remove_queue_item`: Removes an item out of the queue

| Parameter       | Type | Required | Default | Description                                      |
|-----------------|------|----------|---------|--------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                    |
| `queue_item_id` | str  | Yes      | n/a     | The `queue_item_id` of the corresponding item.   |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.play_queue_item`: Plays the given item for the queue

| Parameter       | Type | Required | Default | Description                                      |
|-----------------|------|----------|---------|--------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                    |
| `queue_item_id` | str  | Yes      | n/a     | The `queue_item_id` of the corresponding item.   |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.move_queue_item_up`: Move an item in the queue up one position

| Parameter       | Type | Required | Default | Description                                      |
|-----------------|------|----------|---------|--------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                    |
| `queue_item_id` | str  | Yes      | n/a     | The `queue_item_id` of the corresponding item.   |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.move_queue_item_down`: Move an item in the queue down one position

| Parameter       | Type | Required | Default | Description                                      |
|-----------------|------|----------|---------|--------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                    |
| `queue_item_id` | str  | Yes      | n/a     | The `queue_item_id` of the corresponding item.   |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.move_queue_item_next`: Move an item to the next slot in the queue

| Parameter       | Type | Required | Default | Description                                      |
|-----------------|------|----------|---------|--------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                    |
| `queue_item_id` | str  | Yes      | n/a     | The `queue_item_id` of the corresponding item.   |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.skip`: Skip forward/backwards a specified number of seconds

| Parameter       | Type | Required | Default | Description                                               |
|-----------------|------|----------|---------|-----------------------------------------------------------|
| `entity`        | str  | Yes      | n/a     | Music Assistant player entity                             |
| `skip_seconds`  | int  | Yes      | n/a     | The number of seconds to skip. Negative to skip backwards |
| `username`      | str  | Yes      | n/a     | Music Assistant username to use for the request.          |

`mass_queue.send_command`: Sends a command to the Music Assistant API and returns the response. You may find the various commands by searching for `@api_command` in the [music_assistant/server](http://github.com/music-assistant/server/) repository.

| Parameter         | Type | Required | Default | Description                                 |
|-------------------|------|----------|---------|---------------------------------------------|
| `command`         | str  | Yes      | n/a     | The command to send to Music Assistant      |
| `data`            | dict | No       | None    | Any data to send with the command           |
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration |

`mass_queue.clear_queue_from_here`: Clear the items in a queue after the currently playing item.

| Parameter  | Type | Required | Default | Description                                      |
|------------|------|----------|---------|--------------------------------------------------|
| `entity`   | str  | Yes      | n/a     | Music Assistant player entity                    |
| `username` | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.unfavorite_current_item`: Unfavorite the currently playing item

| Parameter | Type | Required | Default | Description                   |
|-----------|------|----------|---------|-------------------------------|
| `entity`  | str  | Yes      | n/a     | Music Assistant player entity |

</details>

<details>
<summary>Group Actions</summary>

`mass_queue.set_group_volume`: Sets the volume for the group which the provided player belongs to.

| Parameter | Type | Required | Default | Description                   |
|-----------|------|----------|---------|-------------------------------|
| `entity`  | str  | Yes      | n/a     | Music Assistant player entity |

`mass_queue.get_group_volume`: Returns the volume for a player group.

| Parameter | Type | Required | Default | Description                   |
|-----------|------|----------|---------|-------------------------------|
| `entity`  | str  | Yes      | n/a     | Music Assistant player entity |

</details>

<details>
<summary>Player Actions</summary>

`mass_queue.get_player`: Returns the details for a player.

| Parameter | Type | Required | Default | Description                   |
|-----------|------|----------|---------|-------------------------------|
| `entity`  | str  | Yes      | n/a     | Music Assistant player entity |

</details>

<details>
<summary>Collection Actions</summary>

`mass_queue.get_recommendations`: Get recommendations from your music providers.

| Parameter    | Type        | Required | Default | Description                                                                                                              |
|--------------|-------------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `entity`     | str         | Yes      | n/a     | Music Assistant player entity                                                                                            |
| `providers`  | list of str | No       | n/a     | Limit recommendations to the specified provider(s)                                                                       |
| `username`   | str         | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size` | str         | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

---
### Albums
`mass_queue.get_album`: Returns information about an album from the MA server.

| Parameter         | Type | Required | Default | Description                                      |
|-------------------|------|----------|---------|--------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration      |
| `uri`             | str  | Yes      | n/a     | The URI for the playlist                         |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.get_album_tracks`: Returns some or all tracks for the album given by the URI.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the album                                                                                                    |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

---
### Artists
`mass_queue.get_artist`: Returns information about an artist from the MA server.

| Parameter         | Type | Required | Default | Description                                      |
|-------------------|------|----------|---------|--------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration      |
| `uri`             | str  | Yes      | n/a     | The URI for the playlist                         |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.get_artist_tracks`: Returns tracks for the artist given by the URI.

**NOTE**: As of recent, Music Assistant has been returning an empty list unless the URI points to the library and represents an artist with cached entries.
Consider using `mass_queue.get_artist_top_tracks` instead.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the artist                                                                                                   |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

`mass_queue.get_artist_albums`: Returns the albums for the artist given by the URI.

| Parameter         | Type | Required | Default | Description                                              |
|-------------------|------|----------|---------|----------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration              |
| `uri`             | str  | Yes      | n/a     | The URI for the artist                                   |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.         |

`mass_queue.get_artist_top_tracks`: Returns the top tracks for the artist given by the URI.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the artist                                                                                                   |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

`mass_queue.get_artist_top_albums`: Returns the top albums for the artist given by the URI.

| Parameter         | Type | Required | Default | Description                                              |
|-------------------|------|----------|---------|----------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration              |
| `uri`             | str  | Yes      | n/a     | The URI for the artist                                   |

`mass_queue.get_similar_artists`: Returns artists similar to the artist URI passed

| Parameter         | Type | Required | Default | Description                                              |
|-------------------|------|----------|---------|----------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration              |
| `uri`             | str  | Yes      | n/a     | The URI for the artist                                   |

---
### Playlists
`mass_queue.get_playlist`: Returns information about a playlist from the MA server.

| Parameter         | Type | Required | Default | Description                                      |
|-------------------|------|----------|---------|--------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration      |
| `uri`             | str  | Yes      | n/a     | The URI for the playlist                         |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.get_playlist_tracks`: Returns some or all tracks for the playlist given by the URI.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the playlist                                                                                                 |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

`mass_queue.remove_playlist_tracks`: Removes one or more tracks from a playlist based on their position. **IMPORTANT: SEE WARNING BELOW**

| Parameter             | Type        | Required | Default | Description                                       |
|-----------------------|-------------|----------|---------|---------------------------------------------------|
| `config_entry_id`     | str         | Yes      | n/a     | The ID of the used `mass_queue` integration       |
| `playlist_id`         | str         | Yes      | n/a     | The ID of the playlist                            |
| `positions_to_remove` | list of str | Yes      | n/a     | Position(s) of items to remove from the playlist. |
| `username`            | str         | Yes      | n/a     | Music Assistant username to use for the request.  |

`mass_queue.get_dynamic_playlist`: Returns information about a dynamic playlist generated from a media item from the MA server.

| Parameter         | Type | Required | Default | Description                                          |
|-------------------|------|----------|---------|------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration          |
| `uri`             | str  | Yes      | n/a     | The URI for media item used for the dynamic playlist |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.     |

`mass_queue.get_dynamic_playlist_tracks`: Returns some or all tracks for the dynamic playlist for the media item given by the URI.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for media item used for the dynamic playlist                                                                     |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

### ⚠️WARNING: mass_queue.remove_playlist_tracks is bad for your health.⚠️

`mass_queue.remove_playlist_tracks` is **dangerous**.

Music Assistant will use the positions in a playlist to determine which tracks to remove. However, it does not provide an updated playlist immediately, instead waiting for the next refresh.

You must be **VERY** careful if you are using this action. You should **NOT** rely on proper feedback from Music Assistant. If you plan on using this, you MUST plan to work around this.

---

### Podcasts
`mass_queue.get_podcast`: Returns information about a podcast from the MA server.

| Parameter         | Type | Required | Default | Description                                      |
|-------------------|------|----------|---------|--------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration      |
| `uri`             | str  | Yes      | n/a     | The URI for the playlist                         |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request. |

`mass_queue.get_podcast_episodes`: Returns some or all episodes for the podcast given by the URI.

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the podcast                                                                                                  |
| `username`        | str  | Yes      | n/a     | Music Assistant username to use for the request.                                                                         |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

</details>

### Tracks
`mass_queue.get_similar_tracks`: Returns tracks similar to the track URI passed

| Parameter         | Type | Required | Default | Description                                                                                                              |
|-------------------|------|----------|---------|--------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                                                              |
| `uri`             | str  | Yes      | n/a     | The URI for the track                                                                                                    |
| `image_size`      | str  | No       | default | Resize the media images to the selected value. Must be one of `default`, `80px`, `160px`, `256px`, `512px`, or `1024px`. |

`mass_queue.get_track_lyrics`: Returns the lyrics for a track

| Parameter         | Type | Required | Default | Description                                                                       |
|-------------------|------|----------|---------|-----------------------------------------------------------------------------------|
| `config_entry_id` | str  | No       | None    | The ID of the used `mass_queue` integration                                       |
| `uri`             | str  | Yes      | n/a     | The URI for the track                                                             |
| `username`        | str  | No       | n/a     | Music Assistant username to use for the request.                                  |
| `lyrics_type`     | str  | No       | default | The source of lyrics to return. Must be one of `default`, `lrc_lyrics`, or `all`. |

## New Websocket Commands:

The WebSocket commands below can be used by custom cards/integrations along with whatever personal use you may discern.

`mass_queue/get_info`: Returns basic information about a Music Assistant player.

| Parameter         | Type | Required |  Description                   |
|-------------------|------|----------|--------------------------------|
| `type`            | str  | Yes      |  Must be `mass_queue/get_info` |
| `entity_id`       | str  | Yes      |  Music Assistant player entity |

`mass_queue/get_user_info`: Returns basic information for a given user.

| Parameter         | Type | Required |  Description                          |
|-------------------|------|----------|---------------------------------------|
| `type`            | str  | Yes      |  Must be `mass_queue/get_user_info`   |
| `entity_id`       | str  | Yes      |  Music Assistant player entity        |
| `username`        | str  | Yes      |  Username of user to return info for. |

`mass_queue/get_queue_info`: Returns basic information for a player's queue.

| Parameter         | Type | Required |  Description                          |
|-------------------|------|----------|---------------------------------------|
| `type`            | str  | Yes      |  Must be `mass_queue/get_queue_info`  |
| `entity_id`       | str  | Yes      |  Music Assistant player entity        |

`mass_queue/get_image`: Returns image URL

| Parameter         | Type | Required | Default |  Description                                                                                          |
|-------------------|------|----------|---------|-------------------------------------------------------------------------------------------------------|
| `type`            | str  | Yes      | n/a     | Must be `mass_queue/get_queue_info`                                                                   |
| `config_entry_id` | str  | No       | n/a     | Config entry ID for the Mass Queue instance. One of `config_entry_id` or `entity_id` must be passed.  |
| `entity_id`       | str  | No       | n/a     | Entity ID for a Music Assistant media player. One of `config_entry_id` or `entity_id` must be passed. |
| `media_uri`       | str  | Yes      | n/a     | URI for the media item to grab image for.                                                             |
| `force_download`  | str  | No       | false   | Always return encoded image instead of URL.                                                           |
| `image_size`      | int  | No       | None    | Optional; The size of the image to return. Must be one of `0`, `80`, `160`, `512`, or `1024`          |

`mass_queue/get_access_token`: Returns the access token for the media image proxy.

| Parameter         | Type | Required | Default |  Description                                                                                          |
|-------------------|------|----------|---------|-------------------------------------------------------------------------------------------------------|
| `type`            | str  | Yes      | n/a     | Must be `mass_queue/get_access_token`                                                                 |
| `config_entry_id` | str  | No       | n/a     | Config entry ID for the Mass Queue instance. One of `config_entry_id` or `entity_id` must be passed.  |
| `entity_id`       | str  | No       | n/a     | Entity ID for a Music Assistant media player. One of `config_entry_id` or `entity_id` must be passed. |

`mass_queue/get_image_palette`: Returns the image palette for a media URI

| Parameter         | Type | Required | Default |  Description                                                                                          |
|-------------------|------|----------|---------|-------------------------------------------------------------------------------------------------------|
| `type`            | str  | Yes      | n/a     | Must be `mass_queue/get_queue_info`                                                                   |
| `config_entry_id` | str  | No       | n/a     | Config entry ID for the Mass Queue instance. One of `config_entry_id` or `entity_id` must be passed.  |
| `entity_id`       | str  | No       | n/a     | Entity ID for a Music Assistant media player. One of `config_entry_id` or `entity_id` must be passed. |
| `media_uri`       | str  | Yes      | n/a     | URI for the media item to grab image for.                                                             |


**Note:** Setting `force_download` to true guarantees the image returned will be a b64 encoded image instead of a URL. However, if the user has enabled the `download_local` option in their integration options, the return value will always be an encoded image for all local media, even if `force_download` is false.

## Media Proxy API Endpoint

As many people may experience issues with displaying the images for local media while accessing Home Assistant remotely, an API endpoint was added to help proxy these images.

The basic format for the API endpoint is `/api/mass_queue_proxy/image/{config_entry_id}/{media_item_uri}?token={token}&image_size={size}`

| Parameter         | Type | Required | Default |  Description                                                                                                                 |
|-------------------|------|----------|---------|------------------------------------------------------------------------------------------------------------------------------|
| `config_entry_id` | str  | Yes      | n/a     | Config entry ID for the Mass Queue instance.                                                                                 |
| `media_item_uri`  | str  | Yes      | n/a     | The URI representing the media item you would like to retreive an image for. This **must** be encoded as a URI component.    |
| `token`           | str  | Yes      | n/a     | The access token for the Music Assistant Queue Actions config entry. Can be obtained by using `mass_queue/get_access_token`. |
| `image_size`      | int  | No       | None    | Optional; The size of the image to return. Must be one of `0`, `80`, `160`, `512`, or `1024`                                 |

## Installation

1. Download and install the integration by using the button above.

## Configuration

The integration should automatically detect the active Music Assistant instance and integration. If it does not, add as you normally would from the "Devices & Services" section in the Home Assistant Settings.


# FAQs

## I use a local provider (eg, Filesystem, Plex, Jellyfin, etc) and my images aren't showing up! What gives?!

Local music providers are a bit different than cloud. When you are using Plex or Jellyfin, the image returned is an HTTP URL for their local IP address. This is problematic - most users access Home Assistant via HTTP**S** and modern browsers prohibit mixed content (insecure content on secure sites). For filesystem providers, it's even more difficult as Music Assistant returns their path on the filesystem instead of a URL.

However, there is a workaround!

You may enable the `download_local` option by navigating to the integration's listing in Home Assistant and selecting the cog next to the entry. When this is enabled, the integration will return a proxy URL for any images which are not marked as remotely accessible.

This option will then return a new attribute for these queue items labeled `local_image_encoded`. Custom cards can then utilize this in their code in place of the image URL.

### WARNINGS

* This is not a cure-all and should not be enabled unless you need it.
* This will not have any effect unless any frontend card supports it.
* Loading the integration and updating the queue WILL take much longer. Each item must be downloaded and converted. This is NOT a quick process. Depending on your server, this may take between 2-20 seconds per item.
* This requires that Home Assistant can directly access the Music Assistant server along with the local provider.

## I'm having issues trying to authenticate!

The OAuth flow for Music Assistant and Home Assistant can sometimes be finicky. In most instances, the issue is due to the differences in the expected and the used address for either Music Assistant or Home Assistant. However, there is fortunately a simple fix.

First, complete the process as much as you can. When you receive an error, go to the navigation bar on your browser. Take a note at the address you currently are at and whether it is the address for Music Assistant or for Home Assistant.

Then, simply change the base URL from whatever is displayed to the actual IP and port for MA or HA.

## Where are the entities at?

This integration does not create any new entities. It only provides new actions and WebSocket commands which can be used in scripts, automations, and custom cards.

## I am the creator of a custom card. Can I use these actions in my own card, too?

Of course - this is open-source! The only requirement is that you give credit.

## I would like to sponsor you/the card and/or pay to add a new feature!

While I appreciate it, I am not going to accept any funding.

When someone funds development, there's often an implied belief that the card will keep being developed or the maintainer will provide new projects. I want to be able to drop development on this card when I feel that it is complete. I do not want people to feel misled, cheated, or that I should prioritize their wants over anything else. This card is something I created for myself
