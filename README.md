# Pentiment – Bản Việt hóa

Bản dịch tiếng Việt cho game **Pentiment** (Obsidian Entertainment), kèm bộ cài tự động.

- Dịch toàn bộ ~36.000 câu: hội thoại 3 màn, nhật ký, hướng dẫn, bảng thuật ngữ, giao diện.
- Thêm ngôn ngữ **Tiếng Việt** vào menu Ngôn ngữ của game.
- Phông chữ trong game được bổ sung chữ có dấu tiếng Việt **ghép từ chính nét chữ gốc** của 6 phông (Humanist, Druckeryn, Cursive, Peasant, Textura, Threadpuller), giữ nguyên phong cách thư pháp của game.
- Phông dự phòng: [EB Garamond](https://github.com/octaviopardo/EBGaramond12) (SIL OFL).

## Cài đặt

1. Tải `PentimentVietHoa_v1.0.zip` ở mục [Releases](../../releases), giải nén.
2. Tắt game, chạy `PentimentVietHoa.exe`.
3. Bộ cài tự tìm thư mục game (Steam, GOG...). Nếu không thấy, bấm **Chọn...** để chọn thư mục chứa `Pentiment.exe`.
4. Bấm **Cài Việt hóa**, chờ khoảng 1 phút.
5. Vào game: **Options → Language → Tiếng Việt**.

**Gỡ cài đặt:** chạy lại bộ cài, bấm **Gỡ Việt hóa** — game trở về nguyên bản.

Sau khi game cập nhật (hoặc Steam “Verify integrity”), chạy lại bộ cài và bấm **Cài Việt hóa**.

Không hỗ trợ bản Game Pass (thư mục `WindowsApps` bị Windows khóa).

## Cách hoạt động

Repo **không chứa file nào của game**. Bộ cài tạo mọi thay đổi trên máy người dùng từ file gốc của họ:

- Sao lưu `resources.assets`, `sharedassets0.assets` vào `VietHoa_backup/`.
- Đọc các phông TextMeshPro (SDF), tách dấu từ các chữ có sẵn (á − a, ẹ − e…), ghép thành 81 chữ còn thiếu cho mỗi phông, dựng lại SDF và mở rộng atlas 2048×4096 (`vncompose.py`, `patch_glyphs.py`, `tmpfont.py`).
- Gắn phông dự phòng EB Garamond cho mọi phông.
- Tạo `StreamingAssets/data/languages/vivn.xml` và bảng chuỗi `vivn` từ bản dịch.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `installer.py` | Bộ cài (giao diện Tkinter; dòng lệnh: `python installer.py install|uninstall <thư mục game>`) |
| `vi/*.py` | Bản dịch, mỗi file một bảng chuỗi: `T = {ID: "câu dịch"}` |
| `assets/translations.json` | Bản dịch gộp mà bộ cài dùng |
| `STYLE.md` | Hướng dẫn dịch: thuật ngữ, xưng hô |
| `tools/` | Script kiểm tra (thẻ, lệch ID, thuật ngữ, lỗi đánh máy) |

### Đóng gói bộ cài

```bash
pip install UnityPy numpy scipy pillow pyinstaller
python -m PyInstaller --onefile --windowed --name PentimentVietHoa --add-data "assets;assets" \
  --hidden-import tmpfont --hidden-import vncompose --hidden-import patch_glyphs \
  --collect-all UnityPy installer.py
```

## Góp ý / báo lỗi

Gặp câu dịch sai, khó hiểu hay xưng hô chưa hợp lý, hãy mở Issue kèm ảnh chụp màn hình.

---

Pentiment © Obsidian Entertainment / Xbox Game Studios. Đây là sản phẩm phi thương mại của người hâm mộ, không liên kết với nhà phát hành. Hãy mua game bản quyền để ủng hộ nhà phát triển.
