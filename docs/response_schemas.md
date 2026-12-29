# Music Assistant Queue Actions Schemas

## Service Response Schemas

<details id="mass_queue-get_queue_items">
<summary>`mass_queue.get_queue_items`</summary>

```yaml
[entity_id: str]: list[QueueItemRecord]
```
</details>

<details id="mass_queue-get_recommendations">
<summary>`mass_queue.get_recommendations`</summary>

```yaml
response: list[RecommendationList]
```
</details>

<details id="mass_queue-get_group_volume">
<summary>`mass_queue.get_group_volume`</summary>

```yaml
volume_level: int
```
</details>

<details id="mass_queue-get_playlist_tracks">
<summary>`mass_queue.get_playlist_tracks`</summary>

```yaml
tracks: list[PlaylistItem]
```
</details>

<details id="mass_queue-get_album_tracks">
<summary>`mass_queue.get_album_tracks`</summary>

```yaml
tracks: list[TrackItem]
```
</details>

<details id="mass_queue-get_artist_tracks">
<summary>`mass_queue.get_artist_tracks`</summary>

```yaml
tracks: list[TrackItem]
```
</details>

<details id="mass_queue-get_artist_top_tracks">
<summary>`mass_queue.get_artist_top_tracks`</summary>

```yaml
tracks: list[TrackItem]
```
</details>

<details id="mass_queue-get_artist_top_albums">
<summary>`mass_queue.get_artist_top_albums`</summary>

```yaml
albums: list[Album]
```
</details>

<details id="mass_queue-get_artist_albums">
<summary>`mass_queue.get_artist_albums`</summary>

```yaml
albums: list[Album]
```
</details>

<details id="mass_queue-get_podcast_episodes">
<summary>`mass_queue.get_podcast_episodes`</summary>

```yaml
episodes: list[PodcastEpisodeItem]
```
</details>

<details id="mass_queue-get_album">
<summary>`mass_queue.get_album`</summary>

```yaml
Album
```
</details>

<details id="mass_queue-get_artist">
<summary>`mass_queue.get_artist`</summary>

```yaml
Artist
```
</details>

<details id="mass_queue-get_playlist">
<summary>`mass_queue.get_playlist`</summary>

```yaml
Playlist
```
</details>

<details id="mass_queue-get_podcast">
<summary>`mass_queue.get_podcast`</summary>

```yaml
Podcast
```
</details>

<details id="mass_queue-get_similar_tracks">
<summary>`mass_queue.get_similar_tracks`</summary>

```yaml
tracks: list[TrackItem]
```
</details>

<details id="mass_queue-get_similar_artists">
<summary>`mass_queue.get_similar_artists`</summary>

```yaml
artists: list[Artist]
```
</details>

<details id="mass_queue-get_dynamic_playlist">
<summary>`mass_queue.get_dynamic_playlist`</summary>

```yaml
Playlist
```
</details>

<details id="mass_queue-get_dynamic_playlist_tracks">
<summary>`mass_queue.get_dynamic_playlist_tracks`</summary>

```yaml
tracks: list[TrackItem]
```
</details>

<details id="mass_queue-get_track_lyrics">
<summary>`mass_queue.get_track_lyrics`</summary>

```yaml
lyrics: str | None
lrc_lyrics: str | None
parsed_lyrics: dict[float, str] | None
```
</details>

<details id="mass_queue-get_player">
<summary>`mass_queue.get_player`</summary>

```yaml
Player
```
</details>


## Websocket Response Schemas

<details id="mass-queue-get-info">
<summary>`mass_queue/get_info`</summary>

[EntityInfoResponse](#entityinforesponse) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>

<details id="mass-queue-get-queue-info">
<summary>`mass_queue/get_queue_info`</summary>

[QueueInfoResponse](#queueinforesponse) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>

<details id="mass-queue-get-user-info">
<summary>`mass_queue/get_user_info`</summary>

[User](#user) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>

<details id="mass-queue-get-image">
<summary>`mass_queue/get_image`</summary>

[FetchImageResponse](#fetchimageresponse) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>

<details id="mass-queue-get-access-token">
<summary>`mass_queue/get_access_token`</summary>

[GetAccessTokenResponse](#getaccesstokenresponse) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>


<details id="mass-queue-get-image-palette">
<summary>`mass_queue/get_image_palette`</summary>

Returns `true` if all palettes for an image are set. Returns `false` if any of them are missing or an exception occurs.

[GetImagePaletteResponse](#getimagepaletteresponse) | [FailedWebsocketResponse](#failedwebsocketresponse)
</details>


## Models

<details id="QueueItemRecord">
<summary>QueueItemRecord</summary>

```yaml
queue_item_id: str
media_title: str
media_album_name: str
media_artist: str
media_content_id: str
media_image: str
favorite: bool
```
</details>

<details id="RecommendationList">
<summary>RecommendationList</summary>

```yaml
item_id: str
provider: str
sort_name: str | None
name: str
uri: str | None
icon: str | None
image: str | None
items: list[RecommendationItem]
```
</details>

<details id="RecommendationItem">
<summary>RecommendationItem</summary>

```yaml
media_title: str
media_content_id: str
duration: int
media_image: str | None
favorite: bool = False
item_id: str
name: str
sort_name: str | None
uri: str
media_type: MediaType
image: str | None
```
</details>

<details id="PlaylistItem">
<summary>PlaylistItem</summary>

```yaml
media_title: str
media_content_id: str
duration: int
media_image: str | None
favorite: bool = False
position: int
```
</details>

<details id="TrackItem">
<summary>TrackItem</summary>

```yaml
media_title: str
media_content_id: str
duration: int
media_image: str | None
favorite: bool = False
media_album_name: str | None
media_artist: str
```
</details>

<details id="PodcastEpisodeItem">
<summary>PodcastEpisodeItem</summary>

```yaml
media_title: str
media_content_id: str
duration: int
media_image: str | None
favorite: bool = False
release_date: str
```
</details>


<details id="Album">
<summary>Album</summary>

See [music_assistant_models.media_items.Album](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/media_items/media_item.py#L338)
</details>

<details id="Artist">
<summary>Artist</summary>

See [music_assistant_models.media_items.Artist](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/media_items/media_item.py#L327)
</details>

<details id="Playlist">
<summary>Playlist</summary>

See [music_assistant_models.media_items.Playlist](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/media_items/media_item.py#L387)
</details>

<details id="Podcast">
<summary>Podcast</summary>

See [music_assistant_models.media_items.Podcast](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/media_items/media_item.py#L476)
</details>

<details id="Player">
<summary>Player</summary>

See [music_assistant_models.players.Player](https://github.com/music-assistant/models/blob/ce60c69e3b5e32ca6952e65c323ae2134ace3a7e/music_assistant_models/player.py#L370)
</details>


<details id="BaseMediaItem">
<summary>BaseMediaItem</summary>

```yaml
media_title: str
media_content_id: str
duration: int
media_image: str | None
favorite: bool = False
```
</details>

<details id="FailedWebsocketResponse">
<summary>FailedWebsocketResponse</summary>

```yaml
result: Literal[False]
message: str
```
</details>

<details id="EntityInfoResponse">
<summary>EntityInfoResponse</summary>

```yaml
status: Literal[True]
available: bool
can_group_with: list[str]
connection: EntityInfoConnectionInformation
entries: EntityInfoEntriesInformation
features: list[PlayerFeature]
manufacturer: str | None
model: str | None
name: str
player_id: str
provider: str
queue_id: str | None
server: EntityInfoServerInformation
synced_to: str | None
type: PlayerType
control_entities: PlayerControlEntities
```
</details>

<details id="QueueInfoResponse">
<summary>QueueInfoResponse</summary>

```yaml
status: Literal[True]
autoplay_enabled: bool
crossfade_enabled: bool
display_name: str
ended: bool
flow_mode: bool
playback_speed: float
smart_fades_active: bool
smart_shuffle_active: bool
```
</details>

<details id="User">
<summary>User</summary>

See [music_assistant_models.auth.User](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/auth.py#L85)
</details>

<details id="FetchImageResponse">
<summary>FetchImageResponse</summary>

```yaml
status: Literal[True]
token: str
```
</details>

<details id="GetAccessTokenResponse">
<summary>GetAccessTokenResponse</summary>

```yaml
status: Literal[True]
token: str
```
</details>

<details id="GetImagePaletteResponse">
<summary>GetImagePaletteResponse</summary>

```yaml
status: Literal[True]
palette: ImagePalette
```
</details>

<details id="EntityInfoConnectionInformation">
<summary>EntityInfoConnectionInformation</summary>

```yaml
configuration_url: str | None
url: str | None
```
</details>

<details id="EntityInfoEntriesInformation">
<summary>EntityInfoEntriesInformation</summary>

```yaml
music_assistant: str
mass_queue: str
```
</details>

<details id="PlayerFeature">
<summary>PlayerFeature</summary>

See [music_assistant_models.enums.PlayerFeature](https://github.com/music-assistant/models/blob/cc8b8f4c8302a4dfef51c4b8775aec3188ee1f88/music_assistant_models/enums.py#L630)
</details>

<details id="EntityInfoServerInformation">
<summary>EntityInfoServerInformation</summary>

```yaml
connection: EntityInfoServerConnectionInformation
```
</details>

<details id="PlayerControlEntities">
<summary>PlayerControlEntities</summary>

```yaml
favorite: str | None = None
crossfade: str | None = None
autoplay: str | None = None
bass: str | None = None
treble: str | None = None
loudness: str | None = None
night_mode: str | None = None
speech_enhancement: str | None = None
```
</details>

<details id="EntityInfoServerConnectionInformation">
<summary>EntityInfoServerConnectionInformation</summary>

```yaml
url: str | None
websocket: str
```
</details>

<details id="ImagePalette">
<summary>ImagePalette</summary>

```yaml
primary: tuple[int, int, int] = (0,0,0)
accent: tuple[int, int, int] = (0,0,0)
background_dark: tuple[int, int, int] = (0,0,0)
on_dark: tuple[int, int, int] = (0,0,0)
background_light: tuple[int, int, int] = (0,0,0)
on_light: tuple[int, int, int] = (0,0,0)
```
</details>
