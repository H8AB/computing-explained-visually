# Graphics and interaction traces / 图形与交互轨迹

Complete offline examples for articles 149–151. Python 3.9+ standard library.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

Exact fractions project the declared near/far triangles through a +z camera to
the same outline. A 3×3 viewport has its origin at the top left. The center sample
has weights (1/4,1/4,1/2), strictly inside the triangle; a separate outside point
is rejected by a negative weight. The constant-depth comparison chooses camera-z
2 over 4. This is not an image renderer or the depth representation of every GPU
API. Clipping, edge ownership, projected depth, perspective-correct attribute
interpolation, antialiasing, lighting and transparency need additional handling.

The photo model starts with A/B/C at revision 4; another update advances to 5.
The stale revision-4 confirmation makes no change. Confirmation at 5 moves the
three photos atomically to retained trash under op9, creating 6; undo creates 7.
The inverse is allowed only while originals remain and the whole collection
version is unchanged. Cleanup, a later revision or a repeated undo is rejected.
This conservative teaching contract is not a production database, concurrent
transaction service, universal undo or participant study.

The voice controller uses supplied timestamps: speech ends at 1000 ms, endpoint
decision at 1300, and first audio at 1600. Its 600 ms wait contains 300 ms VAD,
100 transport, 150 model and 50 setup, all fictional. Interruption begins 2200;
detection takes 50 ms and stopping playback 10, ending at wall-clock 2260. The
played portion of audio item A1 is 660 ms relative to its 1600 start. Canceling
response R1, stopping playback and truncating unheard history are separate
commands. Late R1 output at 2300 is ignored. No audio is captured; clocks are
not measured, and no model, WebRTC/API or precise word-aligned transcript runs.
Cancellation does not undo an external action already completed.

本例用精确分数复算相机投影和内部采样点，用固定版本模型核对确认、回收站与撤销，
并用明确的教学时间轴区分生成取消、播放停止和相对音频时长。没有运行真实GPU渲染、
AI服务、音频采集或参与者研究；模型的范围与未覆盖情形均在上文说明。
