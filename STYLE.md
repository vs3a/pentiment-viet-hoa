# Hướng dẫn dịch Pentiment sang tiếng Việt

Pentiment là game phiêu lưu cốt truyện của Obsidian, lấy bối cảnh tu viện Kiersau và thị trấn Tassing
ở Thượng Bavaria, Đế quốc La Mã Thần thánh, thế kỷ 16 (1518–1544). Màn 1–2: họa sĩ Andreas Maler điều tra
các vụ án mạng. Màn 3: Magdalene (con gái thợ in Claus Drucker) vẽ bích họa và tìm hiểu lịch sử thị trấn.
Văn phong: văn học, mộc mạc, có hơi hướng cổ nhưng dễ đọc. Không dùng từ lóng hiện đại. Nông dân nói giản dị,
tu sĩ và quý tộc nói trang trọng hơn.

## Ngữ cảnh người nói (RẤT QUAN TRỌNG cho xưng hô)
Với bảng hội thoại, hãy đọc `ctx/<tên bảng>.txt` thay vì `src/`: mỗi dòng có thêm `[Người nói (giới tính) → Người nghe]`.
`LỰA CHỌN của Andreas/Magdalene` = câu người chơi chọn để nói (người nghe thường là nhân vật vừa nói câu trước đó).
Màn 1–2 người chơi là Andreas (nam); Màn 3 người chơi là Magdalene (nữ, ~20 tuổi). Dùng thông tin này để chọn đại từ.
Nếu ghi `?` thì tự suy ra từ nội dung. File đích vẫn chỉ chứa văn bản đã dịch (không chép phần [..]).

## Định dạng nguồn và đích
- Nguồn: `src/<tên bảng>.txt`, mỗi dòng `ID<TAB>văn bản`. Xuống dòng trong văn bản được ghi là `\n` (hai ký tự).
- Đích: `vi/<tên bảng>.py` (cùng tên file, đuôi .py), nội dung:
  ```python
  # -*- coding: utf-8 -*-
  T = {
  0:"...",
  1:"...",
  }
  ```
  Dùng chuỗi Python hợp lệ. Trong chuỗi, viết `\n` cho xuống dòng (giữ đúng số lượng và vị trí như nguồn),
  thoát dấu nháy cùng loại (`\"`). Không bỏ sót ID nào; dòng nguồn rỗng thì dịch thành chuỗi rỗng `""`.
- Sau khi ghi, BẮT BUỘC chạy `python check_vi.py <tên bảng>` và sửa đến khi in `OK`.

## Thẻ và ký hiệu — giữ nguyên tuyệt đối
- Các thẻ `<red>…</red>`, `<blue>`, `<green>`, `<whisper>`, `<shake>`, `<frantic>`, `<xg>`, `<dt>`, `<size=70%>`…:
  giữ nguyên thẻ, chỉ dịch chữ bên trong. Số lượng thẻ phải khớp nguồn. Thẻ `<red>` thường đánh dấu
  từ khóa/tên riêng/tiếng Latin — đặt thẻ quanh cụm từ tương ứng trong bản dịch.
- Chỗ trống `{0}`, `{1}`, `{0:d}`… giữ nguyên.
- Lựa chọn trong ngoặc vuông dịch nhưng giữ ngoặc: `[Say nothing.]` → `[Không nói gì.]`, `[Lie]` → `[Nói dối]`.
- Câu tiếng Latin, tiếng Đức, tiếng Ý… cố ý để nguyên trong bản gốc thì giữ nguyên (không dịch),
  trừ khi bản gốc tự dịch nghĩa ngay sau đó.
- Không thêm hay bớt ý. Không thêm chú thích của người dịch.

## Tên riêng
Giữ nguyên tên người, tên địa danh (Andreas, Magdalene, Tassing, Kiersau, Gernot, Piero, Otto…).
- Tu viện Kiersau; thị trấn Tassing; Bàn Tay Vàng (Golden Hand, quán trọ); Bàn Tay Thánh Moritz;
  Đêm Thánh Gioan (Saint John's Eve); Mithraeum; Nymphaeum; Old Bailey (giữ nguyên).
- Thánh: Saint X → Thánh X (Thánh Moritz, Thánh Satia, Thánh Phaolô, Thánh Phêrô, Thánh Gioan, Đức Mẹ).
- Biệt danh dịch: Black Til → Til Đen; Ill Peter → Peter Ốm; Big Jorg → Jorg Bự; Old Otto → Lão Otto;
  Lady Salomea → Phu nhân Salomea; Smokey giữ nguyên; Lucky giữ nguyên.

## Thuật ngữ
| Anh | Việt |
|---|---|
| abbey / monastery | tu viện |
| convent / nunnery | nữ tu viện |
| abbot | viện phụ (xưng hô: "Viện phụ", hoặc "Cha" khi thân) |
| prior / prioress | tu viện phó / nữ tu viện phó |
| Mother Franziska / Mother Superior | Mẹ Bề trên Franziska / Mẹ Bề trên |
| Brother X / Sister X / Father X | Thầy X / Sơ X / Cha X |
| monk / nun / novice | tu sĩ / nữ tu / tập sinh |
| priest / bishop / archdeacon | linh mục / giám mục / tổng phó tế |
| scriptorium / refectory / chapter house | phòng chép sách / nhà ăn / phòng họp |
| Mass / vespers / Matins… | Thánh lễ / Kinh Chiều / Kinh Đêm (giờ kinh: Kinh Đêm, Kinh Sáng, Giờ Nhất, Giờ Ba, Giờ Sáu, Giờ Chín, Kinh Chiều, Kinh Tối) |
| God / Lord / Christ | Chúa / Chúa / Chúa Kitô |
| heresy / heretic | dị giáo / kẻ dị giáo |
| Lutheran / Reformation | người theo Luther / cuộc Cải cách |
| baron / count / Emperor / Pope | nam tước / bá tước / Hoàng đế / Giáo hoàng |
| peasant / townsfolk | nông dân / dân thị trấn |
| miller / mill | thợ xay / cối xay |
| journeyman / apprentice / master | thợ bạn / học việc / thợ cả (master artist: bậc thầy) |
| mural | bức bích họa |
| printing press / printer | máy in / thợ in |
| Pfennig, Gulden, Lansquenet, Wanderjahre | giữ nguyên |
| the Law Day / Final Day of Law | Ngày Phán xét cuối cùng (Final Day of Law) |

## Xưng hô
Chọn theo quan hệ, tuổi, địa vị — giữ nhất quán trong cùng một cuộc hội thoại.
- Andreas (khoảng 25 tuổi ở Màn 1, 32 tuổi Màn 2) với người cùng lứa: tôi – anh/chị/cô; với người lớn tuổi: tôi – ông/bà;
  với trẻ con: tôi/chú – cháu/em; với linh mục: con – Cha; với viện phụ, quý tộc: tôi – ngài.
- Tu sĩ với nhau: tôi – thầy (hoặc huynh/đệ khi thân thiết, tùy văn cảnh).
- Nông dân với Andreas: tôi – anh/cậu (thân), ông (kính trọng, khi Andreas lớn tuổi hơn ở Màn 2).
- Quý tộc nói với thường dân: ta – ngươi. Kẻ thù, lời mắng chửi: tao – mày (dùng có chừng mực).
- Magdalene (Màn 3, khoảng 20 tuổi): với người lớn tuổi: cháu/tôi – bác/ông/bà/chú/cô; với bạn: tôi – cậu/anh/chị.
- Cha mẹ – con: bố/mẹ – con (gia đình nông dân Bavaria; có thể dùng "cha" trong văn cảnh trang trọng).
- Văn bản hướng dẫn, ghi chú người chơi: gọi người chơi là "bạn".

## Yêu cầu quan trọng nhất của người đặt hàng: DỄ HIỂU và XƯNG HÔ ĐÚNG KIỂU VIỆT NAM
- Người chơi là người Việt bình thường, không phải học giả. Câu phải đọc một lần là hiểu.
  Ưu tiên từ thuần Việt, thông dụng; hạn chế từ Hán-Việt khó, câu dài nhiều mệnh đề. Có thể tách câu dài thành hai câu.
- Khi bản gốc dùng ẩn dụ hoặc thành ngữ tiếng Anh khó hiểu nếu dịch sát, hãy diễn đạt lại ý bằng cách nói tự nhiên của người Việt
  (có thể dùng thành ngữ Việt tương đương nếu hợp bối cảnh châu Âu trung cổ, tránh thành ngữ quá "Việt" như liên quan đến lúa nước, Tết…).
- Xưng hô như người Việt thật sự nói chuyện: luôn chọn cặp đại từ theo tuổi tác, vai vế, mức độ thân thiết; không dùng "bạn"
  trong lời thoại giữa các nhân vật (chỉ dùng "bạn" khi game nói với người chơi). Tránh lạm dụng "ta – ngươi" và "tao – mày":
  "ta – ngươi" chỉ cho quý tộc kiêu ngạo hoặc lời phán xét trang trọng; "tao – mày" chỉ khi thật sự cãi vã, khinh miệt.
  Người lớn tuổi nói với người trẻ: "tôi/bác/ông – cậu/anh/cháu"; người trẻ lễ phép: "cháu/con/em".
  Vợ chồng: "anh – em" hoặc "ông – bà/mình" (người già). Bạn bè nông dân: "tôi – anh/chị", hoặc "tớ – cậu" với người trẻ.
- Đọc toàn bộ một bảng hội thoại trước khi dịch để biết ai đang nói với ai, rồi giữ xưng hô ổn định suốt cuộc trò chuyện.

## Chất lượng
- Dịch tự nhiên như văn viết tiếng Việt, không dịch word-by-word. Giữ giọng điệu nhân vật (hài hước, cay độc, thành kính…).
- Câu ngắn trong khung thoại: tránh dài dòng không cần thiết.
- Nhất quán cách gọi một người/một vật trong toàn bảng.
