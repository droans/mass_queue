######################################################
#                Chart Collections                   #
######################################################

external_templates:
  pmm: templates

templates:
  Chart:
    sort_title: +1_<<num>><<collection_name>>
    sync_mode: sync
    smart_label: random
    # collection_order: custom

  playlist:
    default:
      libraries: Movies, TV Shows
      item_radarr_tag_<<key>>: <<item_radarr_tag>>
      item_sonarr_tag_<<key>>: <<item_sonarr_tag>>
      trakt_url_<<key>>: <<trakt_url>>
      url_poster_<<key>>: https://raw.githubusercontent.com/meisnate12/Plex-Meta-Manager-Images/master/playlist/<<mapping_name_encoded>>.jpg
      name_<<key>>: <<mapping_name>>
      sync_to_users_<<key>>: <<sync_to_users>>
      exclude_users_<<key>>: <<exclude_users>>
    optional:
      - use_<<key>>
      - item_radarr_tag
      - item_sonarr_tag
      - ignore_ids
      - ignore_imdb_ids
      - sync_to_users
      - exclude_users
    allowed_library_types:
      - <<use_<<key>>>>
    ignore_ids: <<ignore_ids>>
    ignore_imdb_ids: <<ignore_imdb_ids>>
    item_radarr_tag:
      - pmm
      - <<item_radarr_tag_<<key>>>>
    item_sonarr_tag: <<item_sonarr_tag_<<key>>>>
    trakt_list: <<trakt_url_<<key>>>>
    cache_builders: 1
    sync_to_users: <<sync_to_users_<<key>>>>
    exclude_users: <<exclude_users_<<key>>>>
    sync_mode: sync
    libraries: <<libraries>>
    url_poster: <<url_poster_<<key>>>>
    summary: <<summary_<<key>>>>
    name: <<name_<<key>>>>

collections:
  IMDb Top 50:
    imdb_search:
      # url: https://www.imdb.com/search/title/?groups=top_250
      imdb_top: 50
      <<: &imdb-defaults
        type: movie,tv_movie
        # language: eng
        country: au,gb,us
        language: en
        language.primary: en
        adult: false
      limit: 100
      votes.gte: 5000
      language: en
      language.primary: en
    sort_title: +1_IMDB Top 50
    <<: &coll-default
      sync_mode: sync
      smart_label: random
      # collection_order: custom
    item_radarr_tag:
      - pmm
      - top-50-movies
  # Best Movies of the 2000s:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2000-01-01,2009-12-31&num_votes=100000,&sort=user_rating,desc
  #     <<: &imdb-time-range-def
  #       <<: *imdb-defaults
  #       rating.gte: 7.0
  #       sort_by: rating.desc
  #       votes.gte: 1000
  #     release.after: 2000-01-01
  #     release.before: 2009-12-31
  #     limit: 40
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2000s
  #   item_radarr_tag:
  #     - pmm
  #     - best-2000s
  # Best Movies of the 2010s:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2010-01-01,2019-12-31&num_votes=20000,&sort=user_rating,desc
  #     <<: *imdb-time-range-def
  #     limit: 40
  #     release.after: 2010-01-01
  #     release.before: 2019-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2010s
  #   item_radarr_tag:
  #     - pmm
  #     - best-2010s
  # Best Movies of 2020:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2020-01-01,2020-12-31&num_votes=5000,&sort=user_rating,desc
  #     <<: *imdb-time-range-def
  #     limit: 20
  #     release.after: 2020-01-01
  #     release.before: 2020-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2020
  #   item_radarr_tag:
  #     - pmm
  #     - best-2020
  # Best Movies of 2021:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2021-01-01,2021-12-31&num_votes=5000,&sort=user_rating,desc
  #     <<: *imdb-time-range-def
  #     limit: 20
  #     release.after: 2021-01-01
  #     release.before: 2021-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2021
  #   item_radarr_tag:
  #     - pmm
  #     - best-2021
  # Best Movies of 2022:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2022-01-01,2022-12-31&num_votes=5000,&sort=user_rating,desc
  #     <<: *imdb-time-range-def
  #     limit: 20
  #     release.after: 2022-01-01
  #     release.before: 2022-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2022
  #   item_radarr_tag:
  #     - pmm
  #     - best-2022
  # Best Movies of 2023:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2023-01-01,2023-12-31&num_votes=5000,&sort=user_rating,desc
  #     limit: 20
  #     release.after: 2023-01-01
  #     release.before: 2023-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2023
  #   item_radarr_tag:
  #     - pmm
  #     - best-2023
  # Best Movies of 2024:
  #   imdb_search:
  #     # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2024-01-01,2024-12-31&num_votes=5000,&sort=user_rating,desc
  #     <<: *imdb-time-range-def
  #     limit: 20
  #     release.after: 2024-01-01
  #     release.before: 2024-12-31
  #   <<: *coll-default
  #   sort_title: +1_IMDB Best of 2024
  #   item_radarr_tag:
  #     - pmm
  #     - best-2024
  Best Movies of 2025:
    imdb_search:
      # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&release_date=2024-01-01,2024-12-31&num_votes=5000,&sort=user_rating,desc
      <<: &imdb-time-range-def
        <<: *imdb-defaults
        rating.gte: 7.0
        sort_by: rating.desc
        votes.gte: 25000   # high vote count = widely seen; 1000 let in obscure films with inflated ratings
      limit: 40
      release.after: 2025-01-01
      release.before: 2025-12-31
    <<: *coll-default
    sort_title: +1_IMDB Best of 2025
    item_radarr_tag:
      - pmm
      - best-2025

  Best Movies of 2026:
    imdb_search:
      <<: *imdb-time-range-def
      votes.gte: 10000   # lower than 2025 because 2026 titles have had less time to collect votes
      limit: 40
      release.after: 2026-01-01
      release.before: 2026-12-31
    <<: *coll-default
    sort_title: +1_IMDB Best of 2026
    item_radarr_tag:
      - pmm
      - best-2026

  Trending Movies:
    template: { name: Chart, num: 2 }
    # trakt_trending: 10
    trakt_chart:
      chart: trending
      limit: 40
      languages: en
      countries: us
    summary: Movies Trending across the internet
    item_radarr_tag:
      - pmm
      - trending-movies
  Popular Movies:
    template: { name: Chart, num: 3 }
    imdb_search:
      <<: *imdb-defaults
      limit: 40
      votes.gte: 10000
      sort_by: popularity.asc   # asc = IMDb popularity rank #1 first; desc returned the LEAST popular
      # url: https://www.imdb.com/search/title/?title_type=feature,tv_movie,documentary,short&sort=moviemeter,asc&num_votes=10000
      # limit: 40
    summary: Popular Movies across the internet
    item_radarr_tag:
      - pmm
      - popular-movies
  #   limit: 50
  Popular Family Animation:
    sort_title: '*Popular Family Animation'
    trakt_list: https://trakt.tv/users/lish408/lists/imdb-popular-family-animation
    item_radarr_tag:
      - pmm
      - popular-animation

playlists:
  Marvel Cinematic Universe (Timeline Order):
    item_radarr_tag:
      - pmm
      - playlist
      - mcu-playlist
    variables:
      key: mcu
    template:
      - name: playlist
        trakt_url: https://trakt.tv/users/donxy/lists/marvel-cinematic-universe
        summary_mcu: The Marvel Cinematic Universe (MCU) is a collection of movies and television series that tell a singular narrative related to Marvel characters, settings and stories. The MCU is a product from Disney and Marvel that brings us heroes from Black Panther and Doctor Strange to Spider-Man and Iron Man.
        ignore_ids:
          - 211387
          - 76535
          - 76122
          - 119569
          - 253980
          - 609681
          - 774752
          - 617126
          - 617127
      - name: arr

  Star Wars (Timeline Order):
    item_radarr_tag:
      - pmm
      - playlist
      - star-wars-playlist
    variables:
      key: starwars
    template:
      - name: playlist
        trakt_url: https://trakt.tv/users/xrayblaster/lists/star-wars-chronological-order
        summary_starwars: A long time ago in a galaxy far, far away, a farm boy on a desert planet dreamed of joining a rebellion and saving a princess from a dark lord, and thus, one of the most successful cinematic sagas of all time was born. What began with one space opera in 1977 quickly grew into a media empire that included toys, comic books, video games, TV series, and memorabilia in every possible form. Today, more than 40 years after it first arrived, Star Wars remains a global pop culture phenomenon, and the story still isn't over.
      - name: arr
