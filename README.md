# YouTube Automation Upload Checklist

![Camera, coastal storyboard prints, and a review card on a creator's editing desk](youtube-upload-cover.jpg)

Run a **YouTube upload checklist** before you hand a video to the person who publishes it. This free kit from SMTasker checks the title, description, and manual chapter timestamps in a local draft, then produces a Markdown report your team can review.

**[Run the example](#run-the-example) · [Get the draft template](upload-template.json) · [Copy the manual checklist](upload-checklist.md)**

Explore [SMTasker’s YouTube automation features](https://smtasker.com/youtube-automation/) for supported workflows on connected Android devices. Use the checklist here for the separate task of preparing a video for upload in YouTube Studio.

## Run the example

1. Choose **Code → Download ZIP** on this repository and extract the files.
2. Open a terminal in the extracted folder. Use Python 3.10 or later.
3. Check the [example draft](example-upload.json), a fictional three-shot editing exercise.

```sh
python check_upload.py example-upload.json
```

![Example report from the fictional coastal video. The title and description are within their limits, and all three manual chapters pass.](example-upload-review.png)

The report includes a title and a combined description you can copy into YouTube Studio. The example runs without account credentials, an API key, or any Python packages.

## Prepare a draft for your own video

1. Copy [upload-template.json](upload-template.json) to `my-upload.json`. Enter the title and description. In JSON, use `\n` inside the description string to insert a line break.
2. If you’re adding chapters, take the total duration in whole seconds from the **final** cut. Put one timestamp and label per item in `chapters`, in playback order. Leave `chapters` empty to review a video without manual chapters.
3. Run the checker again after any changes to the timeline, title, or description. Save a handoff for your reviewer with the command below.

```sh
python check_upload.py my-upload.json --output upload-review.md
```

`--output` creates a new UTF-8 file. Use a new filename when preparing a revised handoff.

| Draft field | What to enter |
| --- | --- |
| `title` | One line that describes what the viewer will get. |
| `description` | The summary, links, and credits you intend to use. Put manual chapter lines in `chapters` so they appear once. |
| `duration_seconds` | The length of the final video in whole seconds, such as `172` for `02:52`. Required when using manual chapters. |
| `chapters` | A list of labeled timestamps such as `"00:38 Pick the three shots"`. The checker also accepts hour timestamps such as `"1:02:30 Review"`. |

## Catch a chapter that is too short

The example's final chapter starts at `01:46` and the video ends at `02:52`. If an editor moves the last marker to `02:46`, the checker flags the six-second final chapter. Review the cut, then move the marker to the correct boundary or merge the short section with the previous chapter.

| Check | What the script looks at |
| --- | --- |
| Title | Required, on one line, up to 100 characters. |
| Full description | Up to 5,000 characters, including the appended chapter list. |
| Manual chapter order | At least three labeled timestamps, beginning at `00:00` and moving forward. |
| Chapter lengths | At least 10 seconds per chapter, including the time from the final marker to the end of the video. |

YouTube documents chapter rules and upload metadata limits in its help center. [Video chapters](https://support.google.com/youtube/answer/9884579) · [Upload details](https://support.google.com/youtube/answer/57407)

## Review the upload in YouTube Studio

Use the [manual checklist](upload-checklist.md) alongside the report. Compare the chapter markers with the actual edit, preview captions, and open the description links. Then confirm the thumbnail, channel, audience, any applicable disclosures, and visibility. If a release is scheduled, check the date and time in Studio.

The script reads a local JSON draft. Your team handles uploading, scheduling, and playback review in Studio.

## Use the checker in an existing workflow

The command returns `0` when its checks pass, `1` when the draft needs changes, and `2` when it cannot read the draft or write the report. With no output path it prints the report to the terminal. The draft stays on your device.

## YouTube automation with SMTasker

For ongoing viewing and engagement workflows, SMTasker documents account selection, sources, schedules, limits, and activity logs for connected Android devices. [See the YouTube automation features](https://smtasker.com/youtube-automation/).
