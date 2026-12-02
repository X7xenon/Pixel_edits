# Character Sticker Report

- Source sprite: crisp 16-bit pixel art character on flat `#00FF00` background.
- Poses required: `point_fwd`, `point_up`, `thumbs_up`, `cup_ear`.
- Keying rule: global green mask `(G > 125) & (G - max(R, B) > 32)` dilated `5x5` by 1 iteration to eliminate JPEG green fringe and enclosed arm/neck pockets.
- Edge despill: clamp green channel to `max(R, B)` on a 2-iteration foreground boundary band.
- Sticker outline: `15px` elliptical dilation of foreground alpha in pure `#FFFFFF`, lightly anti-aliased (`3x3` blur + contrast curve).
- Placement: scaled to `620px` height, right edge at `1080 - 24 = 1056px`, waist flush with bottom edge.
