# Accessible action feedback / 无障碍操作反馈

Serve the generated site and open `examples/accessible-workflow/index.html?lang=en`
or `?lang=zh`. This is a complete optional demonstration for lesson 107, with a
fixed synthetic caption preview, no model API, no photo processing and no server.
The state exists only in the page's memory and resets on reload. Entering a
different instruction does not call a model or alter the fixed preview.

Native named controls support Tab, Enter and Space. The status region uses polite
announcements without scripting focus movement. Pending generation can be
cancelled; its delayed result is ignored. A preview changes no document content.
Explicit confirmation enters applying, then compares the expected document
version at commit. Successful apply saves version 5; supported undo restores the
previous caption as version 6 rather than decreasing the version counter.

The additional-editor button demonstrates a concurrent edit. An older preview
cannot overwrite the resulting document, and undo cannot overwrite a later edit.
This is a local state model, not a database compare-and-swap or security protocol.
Language changes preserve the current state and any custom instruction text.
With JavaScript disabled, bilingual static traces remain and actions are disabled.

Maintainer checks: `node test_model.mjs`. The seven printed checks cover preview,
confirmation, versioned undo, cancellation, stale writes and duplicate/old-job
completion. Browser checks additionally cover keyboard flow, language state,
status text, narrow screens and the no-JavaScript fallback. These implementation
checks do not establish WCAG conformance or replace an independent screen-reader
or user study.

启动静态网站后，可打开上述地址选择中文或英文。这里使用固定的虚构照片说明和预览，
不调用AI、不处理真实照片，也没有服务器。刷新页面会清空内存状态；修改输入文字不会调用模型。

原生控件具有名称、可见焦点和键盘操作；状态区礼貌播报进度，不通过脚本强行移动焦点。
取消只影响尚未完成的生成；确认后才提交修改，并检查预览所依据的版本。
版本4预览确认后保存为5，撤销则恢复内容并生成6。模拟另一位编辑者修改后，
旧预览和过期撤销都不能覆盖新内容。语言切换保留当前过程和自定义输入。

维护检查与浏览器核对提供具体实现证据，不等同于无障碍认证、独立屏幕阅读器测试或读者研究。
