# The demo video

This is the 48-second video on the overview page. It introduces the repository and has no paper behind
it. `paper/` holds the first page and one figure of arXiv:1905.08255 (G. Penington), which the video shows.

To make it again, for example in another voice, set `"voice"` in `video.json` and run:

    ./video voice demo
    ./video check demo      names any word the voice says wrong; fix it with a respelling in video.json
    ./video audit demo
    ./video sheet demo      open the sheet in out/sheets and look at every frame
    ./video render demo
    ./video status demo     every gate has to read pass

A change to the narration in `SCRIPT.md` needs `./video lint demo` and `./video review demo` first.

The overview page plays a smaller copy of `out/demo.mp4`. Make the copy and build the page again:

    ffmpeg -y -i examples/demo/out/demo.mp4 -map 0:v:0 -map 0:a:0 -c:v libx264 -preset veryslow -refs 4 \
      -profile:v high -level:v 4.0 -crf 28 -pix_fmt yuv420p -c:a aac -b:a 64k -ac 1 -movflags +faststart \
      physzip/demo.mp4
    ./video overview

Commit the rebuilt `physzip/index.html` and `physzip/demo.mp4` together. When the commit reaches
`main`, [physics.mp4](https://phys.zip/video) serves both files from this repository.
