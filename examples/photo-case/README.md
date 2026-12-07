# Photo transforms, color and deletion / 照片变换、颜色与删除

The only image input is an original synthetic 4×2 array of opaque RGB color names. Rotate 90 degrees clockwise, crop the upper-left 2×2 pixels, average decoded linear-light sRGB channels and encode them again. The result is (188,188,0); directly averaging the encoded bytes gives (128,128,0). Raw payloads are 24 and 3 bytes, excluding headers and all storage/runtime overhead.

The 4000×3000×3 = 36 MB estimate and 8×36+64 = 352 MB batch budget use decimal MB and hypothetical buffers. No image codec, GPU, face recognizer or generative model runs. The mutable album model keeps photo p1 private to alice, with derived thumbnail/index/cache state. Deletion increments version 7 to 8 and removes those references. Restoring an old snapshot replays revocation state retained outside that snapshot.

Revocation state is in memory here, not a durable backup infrastructure. A real service must store it durably, govern backup retention, prevent access during restore, invalidate caches and copied links, and reconcile replicas. It cannot guarantee that third parties delete copies already obtained. File hashes and provenance assertions cannot establish consent, copyright permission or truth.

唯一图像输入是原创合成的 4×2 不透明 RGB 色块数组，不含真实人物照片。先顺时针转 90 度，再裁左上 2×2 像素；把 sRGB 编码值解码为线性光强，求平均后重新编码，得到 (188,188,0)。直接平均编码字节会得到 (128,128,0)。原始像素负载分别为 24 和 3 字节，不含文件头、存储及运行时开销。

4000×3000×3=36 MB，以及 8×36+64=352 MB 的批次预算，使用十进制 MB 和假设工作区。示例未运行图像编解码器、GPU、人脸识别或生成模型。相册状态模型将 p1 限于 alice 访问；删除使版本从 7 增到 8，并移除缩略图、索引和缓存中的引用。恢复旧快照时，会重放保存在该快照之外的撤回记录。

撤回记录在本例中只保存在内存，不是真实持久化备份设施。生产服务须持久保存撤回记录，治理备份保留期，在恢复期间阻断访问，撤销缓存和复制链接，并核对副本；不能保证第三方删除已经取得的内容。文件哈希和内容来源声明也不能证明同意、版权许可或事实真实。

```sh
python3 photo.py
python3 -m unittest discover -v
```

Python 3.9+; standard library only. The photo and revocation states are in memory only. No learner exercises. Maintainer tests check failures and boundaries. / Python 3.9 及以上，仅用标准库；相册与撤回记录仅存于内存。无读者练习；测试供维护者检查失败与边界。
