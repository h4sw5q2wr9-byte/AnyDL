# Changelog

## 3.18

**Fixed**

- YouTube videos could stop part-way with "Requested format is not
  available". YouTube had refused the stream (HTTP 403), and AnyDL then
  tried a single-file format that YouTube no longer offers, whose error
  hid the real one. A refused stream, or a short list of formats, now tries
  YouTube's other kinds of player first, with the same quality, and if
  everything fails the first real reason is shown.

## 3.17

**New**

- **Compress video to a size**: Half the size, Under 25 MB and Under 10 MB.
  iOS's own compression can only lower the resolution, so a video that is
  already small stayed the same size (1.7 MB → 1.7 MB). These use ffmpeg in
  a-Shell instead: the bitrate is worked out from the video's length, the
  picture is only made smaller when needed, the iPhone's hardware encoder
  does the work, and the result is never bigger than the original. It is
  saved in Files › a-Shell › AnyDL › Edited and opens in a preview.

**Fixed**

- Saving a Media tools result sent the video's file name to a-Shell as part
  of a command, which iOS treats as content from Photos and could ask about
  each time. Edits are now named by date and time, and the command holds no
  text from the video.

## 3.16

**Changed**

- **Reset AnyDL** is now in Settings itself, and **After download** moved to
  Settings › Downloads, where the other download settings are.
- Every menu row, button and list row fits on an iPhone screen without
  being cut off; longer texts were shortened, and a test keeps it that way.
- Continue download shows the progress first ("11 of 36 saved · title"),
  so only the end of a long title can be cut off.
- Removing the download tools during a reset shows a tidy a-Shell screen.
- Allow everything, the welcome page and the README explain what happens
  after Don't Allow, and how to change it in the shortcut's Privacy details.

## 3.15

**Improved**

- **Allow everything once** also sends a photo to a-Shell (a copy, deleted
  right after), because iOS asks separately before content moves from
  Photos to another app, as when a Media tools result is saved.
- It ends with the three iOS switches that stop the questions only iOS can
  ask: Allow Sharing Large Amounts of Data (videos), Allow Deleting Without
  Confirmation, and Paste from Other Apps. The README has a "Never be asked
  again" section with the same list.

## 3.14

**New**

- **Allow everything once** (Settings › Help & setup, and offered on first
  start): AnyDL does one small thing with each kind of access it uses, so
  iOS asks about a-Shell, files, the internet, notifications and Photos all
  at once. Tap Always Allow on each and AnyDL will not need to ask again.

**Fixed**

- Media tools results were saved in the Shortcuts folder in iCloud Drive,
  which failed after Reset AnyDL deleted that folder. They are now saved
  next to the downloads, in Files › a-Shell › AnyDL › Edited.
- The AnyDL folders (Videos, Audio, Photos, Files, Playlists, Edited) are
  made at every start, so they exist from the first start and come back if
  something deleted them. Browse folders works before the first download.

**Faster**

- Start-up asks a-Shell once instead of twice: one background command makes
  the folders and returns the settings and state together.
- Menus show faster: each menu's rows are one action instead of two per row
  (65 row actions became 13).

## 3.13

**New**

- **Reset AnyDL** in Settings › Storage: deletes all of AnyDL's downloads,
  edits, history and settings in the background, so it starts like new,
  with the welcome page. "Reset and remove its download tools" also removes
  yt-dlp and gallery-dl from a-Shell.

**Faster**

- Starting AnyDL reads a-Shell twice (settings, and one state file the
  downloader writes) instead of reading five files, one of them the
  welcome flag in iCloud Drive, which could be slow. The flag now lives in
  the settings.
- The embedded downloader is zipped (the shortcut is about 90 KB smaller)
  and is only unpacked and copied into a-Shell when a-Shell does not have
  this version yet. That first time, a notification says setup can take a
  minute.
- The welcome page is only unpacked when it is shown.

## 3.12

**Changed**

- **Saved by default**: downloads are saved in Files › a-Shell › AnyDL and
  that folder opens, instead of a preview. Settings › After download still
  offers Preview and Save to Photos.
- **Media tools results are saved by themselves** in Files › iCloud Drive ›
  Shortcuts › AnyDL › Edited, so a conversion or compression is never lost
  when the menu is closed. Settings › Storage › Save edits turns this off.

**Improved**

- YouTube: AnyDL sends back the cookies YouTube set in a-Shell's own web
  view, so it looks like the same visitor again, which YouTube's bot check
  questions less often (an idea from SW-DLT). A cookies.txt still comes
  first. Only a-Shell's cookies are read, never Safari's.

**Fixed**

- A video page with an embedded player (such as Vimeo) could "download" the
  player's web page and report success. Embedded players now go through
  yt-dlp, and a web page never counts as a video, audio or image.
- "Only works when logged-in" now gets the plain explanation too.

## 3.11

**Fixed**

- Clear downloads left playlist folders behind, empty. They hold a hidden
  list of finished videos for Continue download, so they never looked
  empty. Such folders are now removed, and a Continue download for a
  deleted playlist is forgotten.

## 3.10

**Fixed**

- Media tools, My downloads, Settings and Download a link opened a-Shell
  with a "no link" error instead of their menu. The shortcut checked
  whether some texts were empty in a way iOS does not support: it counts
  an empty text as a value. The same mistake kept a video or photo shared
  to AnyDL from opening its tools, and could make Cancel in Clear
  downloads delete everything. All such checks now compare with a word.
- Clear downloads only deletes after an explicit choice.

## 3.9

**Improved**

- Playlists no longer look stuck: a-Shell shows which video is being looked
  up ("4/36 Looking up…"), and for a video that fails, why it was skipped
  ("4/36 skipped: YouTube thinks this is a bot").
- Videos that YouTube refuses are tried again right away with YouTube's
  other kinds of player, up to three more rounds, instead of waiting for
  Continue download. Finished videos are skipped in each round.
- When some videos are still missing, the result in Shortcuts has a
  **Continue download** button next to Open in Files and Done, and says
  why they are missing.

## 3.8

**New**

- **Continue download**: a playlist download that stops before it is done
  (a-Shell closed, the connection dropped, YouTube blocked it, or some
  videos failed) can be continued. Open AnyDL without a link and the main
  menu shows Continue download, with how many are saved, for example
  "My list · 12 of 50 saved". Finished videos are kept and skipped, and a
  half-downloaded video goes on where it stopped. Stop it and keep what is
  saved removes the row.
- Playlists now download straight into their folder in Files, so finished
  videos are there, with tidy names, while the rest are still downloading.

## 3.7

**Fixed**

- YouTube playlists could end with "yt-dlp found nothing to download". In a
  playlist, failing videos are skipped so one broken video does not stop the
  rest, but their reasons were thrown away, so YouTube's bot check went
  unnoticed and the other kinds of YouTube player were never tried. Now the
  real reason is shown, and a bot check tries the other players, as for
  single videos.
- "The page needs to be reloaded" from YouTube is treated as a bot check
  too.
- A private or deleted video in a playlist is no longer given as the reason
  when the whole playlist fails.

## 3.6

Built on 3.0, which is the stable version; 3.1 to 3.5 were withdrawn.

**Changed**

- Playlists, channels and profiles have no limit any more. Over 100
  videos, the question says that it is a lot, that it can take very long
  and use a lot of storage, and suggests choosing a number.

## 3.0

The first release with a full redesign: a menu with icons, media tools, an
organized library, and many more settings. (2.8 was never released; its
changes are included here.)

**New**

- **Short menus with submenus** and Back everywhere: with a link, Video,
  Audio, Images, File and More; without one, Download a link, Media tools,
  My downloads and Settings. No menu has more than seven rows.
- **Media tools** in three groups, using iOS's own actions:
  - Video: compress (540p, 720p, 1080p or HEVC), trim, change speed, rotate,
    make a GIF, extract audio.
  - Photo: compress (JPEG or HEIF, never enlarging), resize, convert, remove
    background, remove location and camera info, rotate or flip.
  - Audio: trim, convert (M4A or AIFF), change speed.
  Share a file to AnyDL to open the right group. Results show the size
  before and after and can be saved, shared or edited further.
- **My downloads**: downloads are sorted into Videos, Audio, Photos, Files
  and Playlists in Files, with a list of recent downloads to download again
  or open the original link.
- **Settings** as a list with icons, each row showing its current value:
  video quality (Best, 4K, 1440p, 1080p, 720p, 480p, 360p Data saver, 240p,
  Ask each time), frame rate, video format (most compatible or highest
  quality), audio format (original or MP3 with cover image), subtitles in 15
  languages, after download (preview, save to Photos, keep in Files), how
  long to keep downloads, clear downloads, updates with Check now, and help.
- **Playlists, channels and profiles**: download all, or type how many, up to
  100, into their own folder.
- **Update check**: once a day, and on demand from Settings.
- A welcome page on first run with the setup steps and a link to a-Shell.
- **A tidy a-Shell screen**: it is cleared at the start of each download,
  shows short steps and one progress line per stream with a smooth
  countdown, and ends with a summary: size, resolution, frame rate, codec,
  whether subtitles were added, and where the file is.
- **Clear error messages** for common problems (YouTube bot check, private,
  age-restricted, unavailable or blocked videos, too many requests, no
  connection, no storage), with the technical detail underneath.
- Streaming sites download four pieces at a time.
- **YouTube bot check**: when YouTube answers "Sign in to confirm you're not
  a bot", AnyDL tries three other kinds of YouTube player, then updates
  yt-dlp to its newest build. Optional **YouTube sign-in** with a
  cookies.txt in the AnyDL folder, with a row in Settings and a guide.

**Fixed**

- The quality setting now works for upright videos (TikTok, Shorts), and
  for X videos from the FxTwitter fallback.
- Leaving Settings returns to the main menu.
- Subtitles that fail to download no longer stop the video.
- Choosing a photo for a video tool caused "Encode Media failed … Photo
  Media". Photos pickers now only show the right kind, and files are
  checked by type first, with a clear message instead of an error.
- Settings failed with "Numerical argument out of domain" when the AnyDL
  folder information was written by an older version; it is now read
  without assuming how many lines it has.
- Slow media tools show a notification while they work.
- Subtitles are marked as the default track and no longer added twice for
  YouTube ("en" and "en-orig").
- Compress video › HEVC 4K used a size name Shortcuts does not know.
- A file without a file extension is no longer passed to a media tool.
- A playlist with one video no longer offers "All 1 videos".
- A test suite (104 tests) checks the downloader offline and the shortcut's
  menus, and runs on every push.

## 2.8 (not released)

- **Settings**, a new menu item: video quality (Best, 1080p, 720p, 480p,
  Data saver or Ask each time), audio format (Original or MP3 with cover
  image), and the update check.
- **Playlists, channels and profiles**: download all, or type how many (up
  to 100). They are saved in their own folder in the Files app, with a
  button to open it.
- Leaving Settings returns to the main menu.
- A welcome page on first run with the setup steps, including a link to get
  a-Shell; it opens again from Settings › Help & setup guide.
- X videos from the FxTwitter fallback follow the quality setting too.
- The previous download is kept one run longer, so an open preview of it
  never loses its file.
- The quality setting now works for upright videos (TikTok, Shorts) too:
  "720p" means the short side of the picture. a-Shell shows the resolution
  you got.
- **Update check**: once a day AnyDL looks for a newer release on GitHub and
  offers it once.
- Clearer note when ffmpeg is not available, which limits some videos to
  lower quality, and shorter error messages.

## 2.7

- X posts whose video or images X hides from logged-out visitors, such as
  age-restricted posts, now download through
  [FxTwitter](https://github.com/FxEmbed/FxEmbed)'s public API when yt-dlp or
  gallery-dl cannot get them.

## 2.6

- Downloads now open in a-Shell's own preview, with the same share button,
  instead of switching back to Shortcuts. They are also kept in the Files app
  under On My iPhone › a-Shell › AnyDL. Several files at once still open in
  Shortcuts, which can page through them.
- Fixed large videos not appearing after download. a-Shell's "Get File"
  fails for large files (on iOS 27.2 it crashes Shortcuts outright, see
  [a-Shell issue #1138](https://github.com/holzschu/a-shell/issues/1138)), so
  files over 50 MB never go through it.
- The shortcut no longer waits in the background for a-Shell, so it can no
  longer be left running. When there is something to show in Shortcuts (a
  choice, an error, several files), the downloader starts AnyDL again, even
  if it fails unexpectedly.

## 2.2

- Fixed YouTube downloads opening the YouTube app instead of returning to
  Shortcuts.

## 2.1

- Media files are named `uploader - short title`, without links, hashtags,
  mentions or emoji.
- The menu heading shows only the site name instead of the full link.

## 2.0

- Native menu with four modes: Video, Audio, Gallery and File.
- Items found on a page are chosen from a Shortcuts list.
- Fixed TikTok downloads, and failed downloads now show the downloader's own
  error.

## 1.1

- Fixed the downloaders failing to load right after their first install.

## 1.0

- First version.
