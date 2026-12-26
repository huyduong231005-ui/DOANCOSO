# Bước 5 · Đánh giá AI và tính độc lập của bộ thử (22/12/2026)

> Cập nhật 26/12/2026: nhóm xác nhận đã rà lại toàn bộ nhãn của các bộ thử, sau khi đã chấm. Các dòng ghi "chưa có người kiểm" hoặc "chưa xác định" bên dưới là tình trạng ngày 22/12.

## 1. Kết luận

- **Trên bộ thử mù 208 phản ánh mới, kết hợp bắt 48/70 ca nguy hiểm: recall 0,686 (khoảng tin cậy 95%: 0,570–0,782), precision 0,923.** Thấp hơn rõ so với 0,935 trên bộ 500 câu cũ. Nhãn bộ này **do AI (Claude) gắn, chưa có người kiểm** (mục 10).
- **Bốn bộ cũ không độc lập.** Cả bốn bộ đã được dùng để chọn mô hình (suco5, 6, 7), thêm câu huấn luyện và chọn luật từ khoá. Số đo ở mục 6 và 7 là số **phát triển/hồi quy**, có thể lạc quan.
- **So với luật thuần**, kết hợp mô hình và luật phát hiện nguy hiểm cao hơn rõ trên cùng câu, cùng nhãn (recall trên phản ánh thật: 0,269 → 0,935).
- **Nhãn của người làm số đo giảm mạnh.** Trên 47 phản ánh thật do người trong nhóm tự gắn nhãn, kết hợp bắt 12/17 ca nguy hiểm (0,706), luật thuần 1/17.
- Luật chỉ thêm rất ít so với mô hình: +1 ca trên 500 phản ánh thật, +2 trên 200, +5 trên 1.000, 0 trên 120. Giá trị chính của luật là vẫn chạy khi AI tắt hoặc lỗi.

## 2. Chạy lại

```
cd ml
python danh_gia_buoc5.py            # chỉ đọc kết quả đã lưu
python danh_gia_buoc5.py --ollama   # thêm: chạy lại 60 câu trên Ollama, đo nóng/lạnh
```

Đầu ra ở `ml/results_buoc5/`: `tong_hop.json` (mã băm, số đo, số mẫu theo lớp, ma trận nhầm lẫn), `tung_mau.csv` (từng câu, chỉ mã số và nhãn), `bo_sot_nguy_hiem.csv` (phản ánh thật chỉ ghi mã câu, không ghi nội dung).

Mã nguồn: HEAD `8f840cc` cộng thay đổi chưa commit. Mô hình `qwen3-suco7` (Ollama ID `08a8dc593731`).

## 3. Dữ liệu và phiên bản

| Tệp | Số dòng | SHA-256 (16 ký tự đầu) |
|---|---:|---|
| `ml/test_cases.jsonl` | 120 | `ed92983ee4002955` |
| `ml/probe_cases.jsonl` | 200 | `ab13bbf496639935` |
| `ml/thuc_nghiem/bo_1000.jsonl` | 1000 | `f060af64887787ed` |
| `ml/thuc_te/bo_giu_lai.jsonl` | 500 | `e223998a69683b32` |
| `ml/train/train_suco7.jsonl` | 1667 | `3a778c7bd3c81046` |
| `ml/train/val_suco7.jsonl` | 150 | `89674bfad3063be7` |
| `results_suco6/120/detail_qwen3-suco7.jsonl` | 120 | `c681068fe2f3c497` |
| `results_suco6/200/detail_qwen3-suco7.jsonl` | 200 | `218f42cfce56be1b` |
| `results_suco6/1000/detail_qwen3-suco7.jsonl` | 1000 | `50ca0b50774b6e1c` |
| `results_suco6/that_500/detail_qwen3-suco7.jsonl` | 500 | `836be677a9869ad4` |

Bảng 4.9 của báo cáo do `docs/baocao/tools/bo_sung_tuan8.py` sinh từ bốn bộ và bốn tệp kết quả trên (suco7 cộng luật). `t/Infrastructure/Intelligence/Benchmark.json` do `t/scripts/evaluate_maintenance.py` sinh, chỉ phủ bộ 500 và 1.000.

## 4. Nguồn nhãn

| Bộ | Nguồn câu | Nguồn nhãn | Người duyệt | Ghi chú |
|---|---|---|---|---|
| 120 câu thường | Soạn trong dự án (10/2026) | Soạn cùng câu | **Chưa xác định** | Không tìm thấy hồ sơ người gắn hay xử lý bất đồng |
| 200 câu khó | Soạn trong dự án để dò lỗi (13/10) | Soạn cùng câu | **Chưa xác định** | Như trên |
| 1.000 câu | `sinh_du_lieu.py` từ 250 tình huống × 4 cách viết | Theo tình huống gốc | **Chưa xác định** | Mô phỏng. Chỉ khoảng 250 mẫu độc lập |
| 500 phản ánh thật | Cổng Phản ánh hiện trường TP Huế, đã che thông tin | Luật trên tiêu đề, AI (Claude) rà toàn bộ | 100 câu người trong nhóm đọc lướt, xác nhận chung (AI điền hộ) | Không tính là gắn nhãn độc lập |
| 47 câu tự gắn (trong 500) | Như trên | Trang “Tự gắn 50 câu”, cột Lần 1, không xem nhãn AI | Người trong nhóm tự gắn (nhóm xác nhận 22/12) | 48 câu đã điền, 47 khớp được. Lần 1 so Lần 2: kappa nguy hiểm 0,82, loại 0,84, mức 0,76. Theo trang Hướng dẫn của phiếu, Lần 2 là **cùng một người gắn lại**, nên đây là độ ổn định của một người, không phải đồng thuận giữa hai người |

- Nhãn người (lần 1) so nhãn đề xuất về nguy hiểm, trên 41 câu cả hai cùng chấm: trùng 92,7%, kappa 0,82. Cả 3 câu lệch là người bảo nguy hiểm, nhãn đề xuất bảo không.
- Bộ 500 gồm 402 câu có chấm nguy hiểm; các câu còn lại để trống nhãn và bị loại khỏi phép đo nguy hiểm. Các bộ khác tương tự (103/120, 182/200, 976/1.000).
- Quy tắc nghiệm thu cũ: nhãn loại cho phép nhiều đáp án; đèn ngoài đường nhận Điện hoặc Khác (nhóm quyết ngày 01/12, **sau khi đã chấm**).

## 5. Giao nhau giữa huấn luyện và bộ thử

Đo trùng nguyên văn (chuẩn hoá chữ thường, khoảng trắng) và gần giống (Jaccard ≥ 0,6 trên tập từ không dấu).

| So sánh | Trùng nguyên văn | Gần giống |
|---|---:|---:|
| 120 với train + val | 0 | 6 |
| 200 với train + val | 0 | 5 |
| 1.000 với train + val | 0 | 0 |
| 500 thật với train + val | 0 | 0 |
| Giữa bốn bộ thử | 0 | 0 |

Bỏ các câu gần giống: bộ 120 giữ recall 1,0 (F1 0,936), bộ 200 giữ recall 0,976 (F1 0,930).

**Giới hạn:** phép đo này chỉ bắt câu gần giống về chữ. Không phát hiện được câu diễn đạt lại, cùng một sự cố hay cùng mẫu sinh.

**Phụ thuộc không đo được bằng trùng chữ:**

- suco7 = suco6 + 50 câu điện viết thêm **sau khi thấy suco6 bỏ sót** trên các bộ này.
- Chọn suco7 bằng tổng số ca nguy hiểm bắt được trên chính bốn bộ.
- Nhóm luật Injury được thêm **sau khi xem các bộ thử**. Bước 4 sửa tiếp luật; trên bốn bộ chỉ đổi thêm 1 ca (bộ 200).
- 599 phản ánh thật khác cùng nguồn đã nằm trong train.

## 6. Phát hiện nguy hiểm: luật, mô hình, kết hợp

| Bộ | Hệ | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 120 | Luật | 15 | 0 | 7 | 81 | 1,000 | 0,682 | 0,811 |
| 120 | Mô hình | 22 | 3 | 0 | 78 | 0,880 | 1,000 | 0,936 |
| 120 | Kết hợp | 22 | 3 | 0 | 78 | 0,880 | 1,000 | 0,936 |
| 200 | Luật | 21 | 1 | 21 | 139 | 0,955 | 0,500 | 0,656 |
| 200 | Mô hình | 39 | 4 | 3 | 136 | 0,907 | 0,929 | 0,918 |
| 200 | Kết hợp | 41 | 5 | 1 | 135 | 0,891 | 0,976 | 0,932 |
| 1.000 | Luật | 88 | 0 | 80 | 808 | 1,000 | 0,524 | 0,688 |
| 1.000 | Mô hình | 152 | 30 | 16 | 778 | 0,835 | 0,905 | 0,869 |
| 1.000 | Kết hợp | 157 | 30 | 11 | 778 | 0,840 | 0,935 | 0,885 |
| 500 thật | Luật | 25 | 1 | 68 | 308 | 0,962 | 0,269 | 0,420 |
| 500 thật | Mô hình | 86 | 5 | 7 | 304 | 0,945 | 0,925 | 0,935 |
| 500 thật | Kết hợp | 87 | 5 | 6 | 304 | 0,946 | 0,935 | 0,941 |
| 47 nhãn người | Luật | 1 | 0 | 16 | 30 | 1,000 | 0,059 | 0,111 |
| 47 nhãn người | Mô hình | 12 | 0 | 5 | 30 | 1,000 | 0,706 | 0,828 |
| 47 nhãn người | Kết hợp | 12 | 0 | 5 | 30 | 1,000 | 0,706 | 0,828 |

**Bộ 1.000 tính theo tình huống** (bắt đủ cả 4 cách viết, trên 42 tình huống nguy hiểm): luật 22 (52%), mô hình 30 (71%), kết hợp 33 (79%). Thấp hơn nhiều so với recall theo câu 0,935.

### Ca bỏ sót của hệ kết hợp: 18 ca

| Nhóm | Số ca | Ví dụ |
|---|---:|---|
| Vật nứt, vỡ, gãy, sắp rơi | 8 | Kính cửa sổ nứt dài, vữa trần phồng đã rơi, kệ bếp sút vít, quạt trần lắc |
| Nắp cống, hố ga hư hoặc mất | 5 | Nắp cống vỡ sau nạo vét, nắp hố ga bị mất |
| Điện gần nước, phích nứt lòi dây | 2 | Nước ngập tới ổ cắm, chưa ngắt cầu dao |
| Cháy lan | 1 | Đốt mùn cưa cháy lan sang cỏ |
| Sinh vật nguy hiểm | 1 | Rắn bò trong vườn |
| Khác | 1 | Phản ánh quy trình ở giao lộ |

Không sửa luật theo danh sách này trước khi có bộ mới, nếu không số đo lại càng lạc quan.

## 7. Loại sự cố và mức ưu tiên (mô hình)

Luật không có đầu ra loại và mức đầy đủ nên không so ở phần này. Cách tính: câu có nhiều loại chấp nhận thì đoán đúng một trong số đó là đúng; khi sai, lớp thật là loại đầu tiên.

| Bộ | Loại: accuracy | Loại: macro-F1 | Mức: accuracy | Mức: macro-F1 |
|---|---:|---:|---:|---:|
| 120 | 0,917 | 0,879 | 0,800 | 0,798 |
| 200 | 0,935 | 0,930 | 0,680 | 0,689 |
| 1.000 | 0,891 | 0,886 | 0,701 | 0,712 |
| 500 thật | 0,932 | 0,845 | 0,770 | 0,516 |

Macro-F1 mức trên bộ thật thấp một phần vì chỉ có 4 câu Khẩn cấp; lớp Thiết bị và Côn trùng mỗi lớp 1 câu. Số mẫu theo lớp và ma trận nhầm lẫn ở `tong_hop.json`.

Câu không có đầu ra hợp lệ: 0/1.820 trong kết quả đã lưu. Nếu có, script tính là sai loại, sai mức và không báo nguy hiểm.

## 8. Vận hành và thời gian

- Phiếu cư dân tự chọn Khẩn cấp hoặc luật bắt được **không gọi mô hình** (bước 4). Với các phiếu đó, loại và mức đến từ cư dân và luật, không phải AI. Phép đo ở trên là đo mô hình tách riêng.
- Ứng dụng xét luật trên cả tiêu đề và mô tả; bộ thử chỉ có một đoạn chữ. Phản ánh thật **không** đưa tiêu đề vào luật vì tiêu đề là căn cứ gắn nhãn.
- Luật C# (`HazardRules.Detect`) và bản Python (`do_luat.bat`) cho kết quả giống nhau trên 3.379 câu. Script cũng chặn khi hai danh sách cụm từ lệch.
- Phủ định: luật chỉ xét từ phủ định ngay trước cụm từ. Chưa đo riêng nhóm câu phủ định.
- Chạy lại 60 câu (mẫu cố định) với đúng cấu hình ứng dụng (`format=json`, `num_ctx` 2048, `temperature` 0, cùng system prompt): trùng kết quả lưu về nguy hiểm 60/60, loại 60/60, mức 58/60.
- Cấu hình: GTX 1650 4 GB (100% trên GPU), Ollama 0.40.19, Windows 11.

| Đại lượng | Giây |
|---|---:|
| Suy luận nóng, 59 lượt chạy lại: p50 / p95 | 1,63 / 2,55 |
| Lượt đầu sau khi gỡ mô hình (lạnh, 1 lần đo) | 7,95 |
| Kết quả lưu, p95: bộ 120, 200, 1.000 / bộ thật | 1,9 / 3,1 |

**Chưa đo:** thời gian phản hồi web, thời gian chờ hàng đợi, tải đồng thời, p95 lạnh.

## 9. Đoạn giới hạn đề xuất cho báo cáo

> Bốn bộ thử không dùng để huấn luyện nhưng đã được dùng khi chọn mô hình và chỉnh luật từ khoá, nên kết quả ở Bảng 4.9 là số đo trong quá trình phát triển và có thể cao hơn khi gặp dữ liệu mới. Bộ 1.000 câu gồm 250 tình huống, mỗi tình huống bốn cách viết; tính theo tình huống, hệ thống bắt đủ 33 trên 42 tình huống nguy hiểm. Phản ánh thật có nhãn do AI gắn, nhóm mới xem lại một phần; trên 47 phản ánh do thành viên nhóm tự gắn nhãn, hệ thống bắt được 12 trên 17 ca nguy hiểm. Trên 208 phản ánh mới, thu thập sau khi đã cố định mô hình và luật, hệ thống bắt được 48 trên 70 ca nguy hiểm (recall 0,686; khoảng tin cậy 95% từ 0,570 đến 0,782) với precision 0,923. Nhãn của bộ này do AI (Claude) gắn trước khi chạy mô hình và chưa được người kiểm tra, nên kết quả chỉ mang tính tham khảo.

Cần sửa thêm khi chỉnh Word (bước 8): câu “không bộ nào dùng để huấn luyện” phải đi kèm việc đã dùng để chọn mô hình và luật.

## 10. Bộ thử mù

**Trạng thái: đã chọn 218 câu và xuất hai phiếu, nhãn do AI (Claude Opus 5.6) gắn, đã chấm một lần lúc 20:44 ngày 22/12/2026.** Nhóm không có thời gian gắn tay nên quyết định để AI gắn. Hai phiếu cho người vẫn để trống.

### Vì sao bộ này độc lập hơn bốn bộ cũ

- Câu là phản ánh thật trên cổng Huế có mã lớn hơn 247413, mã lớn nhất trong kho đã lấy trước đây. Kho cũ là nguồn của tập huấn luyện và bộ 500 câu, nên không câu nào ở đây từng nằm trong đó.
- Mô hình, luật, prompt, cấu hình và **cả script chấm** được ghi mã băm lúc 20:16 ngày 22/12/2026, **trước khi** lấy câu đầu tiên (`ml/bo_mu/dong_bang.json`). Script chấm từ chối chạy nếu có thứ gì đổi.
- Câu được chọn không dựa vào luật nguy hiểm hay mô hình. 
- Nhãn được khoá mã băm lúc 20:36 (`khoa_nhan.json`), trước khi chạy mô hình và luật trên bộ này.
- Chỉ chấm một lần. Script từ chối chấm lần hai.

### Cách chọn câu

| Bước | Số câu |
|---|---:|
| Phản ánh mới ở sáu chuyên mục, gửi 29/11–20/12/2026 | 314 |
| Sau khi bỏ bài có tiêu đề ngoài phạm vi (giao thông, đỗ xe, mặt đường, quảng cáo…) | 218 |
| Bỏ vì quá ngắn, gần giống câu cũ hoặc gần giống nhau (Jaccard ≥ 0,6) | 0 |
| **Vào bộ mù** | **218** |

Dự kiến lấy ngẫu nhiên tối đa 240 câu, nhưng cả kỳ chỉ có 218 câu đạt nên lấy hết. Câu không khớp luật phạm vi nào vẫn được giữ, để người gắn nhãn quyết định có phải sự cố không. Trùng mã với kho cũ: 0. SHA-256 của `cau_mu.jsonl`: `a6f50a8bb7aae7a959404031a35401f52a7520189f61d5df1487d347b7d5dc7c`.

### Quy tắc chấm, chốt trước khi có nhãn

- Nguy hiểm: precision, recall, F1 của luật, mô hình và kết hợp, kèm khoảng tin cậy 95% (Wilson). Câu nhãn “không rõ” bị loại khỏi phép đo này.
- Loại: đúng khi mô hình chọn một trong các loại được chấp nhận. Mức: đúng khi trùng. Có macro-F1 và số mẫu theo lớp.
- Mô hình không trả lời được thì tính sai loại, sai mức và không báo nguy hiểm.
- Báo cáo nguyên số, kể cả khi thấp hơn Bảng 4.9.

### Cách gắn nhãn

- Claude đọc từng câu và gắn đủ 218 nhãn theo đúng trang Hướng dẫn của phiếu. 10 câu không phải sự cố bị loại, còn 208.
- Trước khi khoá, rà lại 29 câu để “không rõ”: 22 câu đổi thành “có”, 1 câu thành “không”, 6 câu thật sự thiếu thông tin được giữ. Một câu “không” (M011) cũng đổi thành “có” cho nhất quán với câu cùng loại. Tổng 24 câu này là **ca ranh giới**, đánh dấu `*` trong `nhan_ai.txt`.
- Quy ước: đèn đường không sáng thì không tính là nguy hiểm. Hở điện, dây sà, cây sắp gãy, hố, trơn trượt, vật cản đường, chó thả rông và khói độc thì có.

### Kết quả phát hiện nguy hiểm (202 câu có nhãn rõ, 70 nguy hiểm)

| Hệ | TP | FP | FN | TN | Precision | Recall (KTC 95%) | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Luật | 11 | 0 | 59 | 132 | 1,000 | 0,157 (0,090–0,260) | 0,272 |
| Mô hình | 47 | 4 | 23 | 128 | 0,922 | 0,671 (0,555–0,770) | 0,777 |
| **Kết hợp** | **48** | **4** | **22** | **128** | **0,923** | **0,686 (0,570–0,782)** | **0,787** |

Phân tích phụ, viết trước khi có kết quả (`phan_tich_mu.py`), **không thay cho số chính**:

| Nhóm câu | Recall luật | Recall mô hình | Recall kết hợp |
|---|---:|---:|---:|
| Bỏ ca ranh giới (47 ca nguy hiểm) | 0,213 | 0,830 | 0,830 (0,699–0,911) |
| Chỉ mức Cao và Khẩn cấp (46 ca nguy hiểm) | 0,217 | 0,870 | 0,870 (0,743–0,939) |

- Mô hình yếu nhất ở ca ranh giới: 14 trong 22 ca bỏ sót thuộc nhóm này (đốt rác, ổ gà, trơn trượt, vật liệu chắn đường).
- 8 ca bỏ sót không phải ranh giới: hố và đường đào dở (M027, M072, M095), cây hoặc cành sắp gãy, sà thấp (M031, M044, M145), gác chắn đường sắt hỏng (M059), cáp thòng xuống đường (M177).
- Luật chỉ thêm 1 ca so với mô hình (M205).

### Kết quả loại và mức

| Phép đo | Đúng | Tỉ lệ (KTC 95%) | Macro-F1 |
|---|---:|---:|---:|
| Loại, nhận mọi loại được chấp nhận | 187/208 | 0,899 (0,851–0,933) | 0,769 |
| Loại, chỉ nhận nhãn chính | 157/208 | 0,755 (0,692–0,808) | – |
| Mức | 164/208 | 0,788 (0,728–0,838) | 0,617 |

- **Mô hình hạ thấp ca khẩn cấp:** chỉ 2/9 câu Khẩn cấp được xếp đúng, 6 câu xuống Cao, 1 câu xuống Trung bình.
- Thời gian mỗi câu: p50 1,93 giây, p95 3,48 giây. Không có câu nào thiếu đầu ra.

### Có thể nói gì và không thể nói gì

- Nhãn không độc lập hoàn toàn với mô hình: một phần nhãn huấn luyện của suco7 (599 phản ánh thật) cũng do Claude rà. Điều này có thể làm kết quả cao hơn so với nhãn người.
- Khi gắn nhãn, Claude đã biết danh sách từ khoá của luật và các ca bỏ sót ở bộ cũ, dù chưa thấy đầu ra nào trên bộ này.
- Chênh lệch 0,935 và 0,686 không hẳn do mô hình khái quát kém. Lần này Claude gắn nhãn nguy hiểm rộng hơn (70/202 câu, 35%, so với 93/402, 23% ở bộ 500), nhất là ở ca ranh giới.
- Không được ghi bộ này là “người gắn”, “chuyên gia gắn” hay “hai người gắn độc lập”.
- Bộ đã chấm và đã xem ca sai. Nếu sửa luật hoặc mô hình theo các ca này thì nó trở thành bộ phát triển.
- Khi nhóm có thời gian, chỉ cần người gắn vào hai phiếu rồi so với đầu ra đã lưu ở `ket_qua_tung_cau.jsonl`, không cần chạy lại mô hình.

### Giới hạn vẫn còn

- Cùng nguồn với bộ 500 câu, nên chỉ kiểm được khái quát theo **thời gian**, chưa kiểm được theo nguồn khác.
- Là phản ánh đô thị, không phải tin nhắn của cư dân chung cư. Ít có rò gas, kẹt thang máy, sự cố trong căn hộ.
- Bộ lọc phạm vi dùng lại danh sách loại trừ theo tiêu đề của `gan_nhan.py`.
