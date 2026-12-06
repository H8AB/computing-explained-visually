# A triangle becomes pixels / 三角形怎样变成像素

Complete lesson 32 demonstration; no assignment and no dependencies to install.
Serve the repository's generated `docs/` and open
`/examples/pixel-viewer/index.html?lang=en` or `?lang=zh`.
The source directory also works with an ordinary local HTTP server.

The four states show original vertices `(1,1),(3,1),(1,3)`, translation by
`(+1,+1)`, center sampling, and the raster result. Coordinates increase rightwards
and downwards. On the 6×6 grid, a cell's center is `(column+.5,row+.5)`.
The explicit rule `x>=2 && y>=2 && x+y<=6` includes diagonal-boundary centers,
giving exactly three zero-based cells: `(2,2),(3,2),(2,3)`.
This chosen convention is a teaching model, not a full production rasterizer.

四个状态分别展示原始顶点、平移、中心采样和结果。坐标 x 向右、y 向下，
格子使用以零为起点的列/行。显式包含对角边界中心，得到三个格子。
这不是完整渲染器；真实系统还有覆盖率、边界约定与抗锯齿。

Native buttons support Tab, Enter and Space. Back/next/reset are bounded;
playback starts only on request, can be paused, stops at the last state and
stops when the page becomes hidden. Reduced-motion preference disables timed
playback while keeping manual stepping. Changing language preserves the state.
Text alternatives describe every state, and the initial static illustration and
bilingual state descriptions remain when JavaScript is off.

SVG supplies scalable geometry and a named image, but does not automatically
make the whole application accessible. The example additionally supplies labels,
visible focus, text descriptions, status and motion controls. Maintainer checks
cover implementation behavior; no independent accessibility audit or learner
study has been performed.

```sh
node examples/pixel-viewer/test_model.mjs
```

The optional maintainer geometry/state check needs Node.js 18+; reading the
course and building its static pages still need only a browser and Python 3.9+.
