# Bước 6: use case, sơ đồ và bảng truy vết

Cập nhật 22/12/2026. Tài liệu làm việc của nhóm, dùng để sửa Word ở bước 8. Hai bản Word gốc chưa bị sửa.

> **Đổi ngày 26/12/2026 (migration `GopBangSuCo`), 25 bảng còn 23.** Các mục dưới ghi theo tên lúc đó. Tên hiện nay: `YeuCauBaoTri` → `YeuCauSuCo`, `CauHinhDieuPhoiTho` → `HoSoTho`, `LichKiemTraBaoTri` → `LichKiemTra`; `NhomSuCoBaoTri` thành cột `YeuCauSuCo.YeuCauGocId`; `NhatKyQuyetDinhBaoTri` và `DuyetMauBaoTri` gộp thành `NhatKyPhanLoai`, phần sửa phân loại, gộp và tách nhóm chuyển sang `LichSuYeuCau` (cột `LoaiSuKien`).

Tệp nguồn sửa được:

- UML, ERD, lược đồ, ngữ cảnh: `docs/baocao/staruml/BaoCao_DACN_v2.mdj`, sinh từ `docs/baocao/tools/so_do_v2.py`.
- BPMN: `docs/baocao/bpmn/AsIs.bpmn`, `ToBe.bpmn`, `ThuPhi.bpmn`, sinh từ `docs/baocao/tools/bpmn/sinh_bpmn.py`.
- Ảnh: `docs/baocao/images_v2/`.

`BaoCao_DACN.mdj` là bản cũ, không dùng cho báo cáo hiện tại.

## 1. Cách chọn use case

Một ô chỉ được giữ làm use case khi trả lời được ba câu: tác nhân nào cần, xong thì họ được gì, hệ thống để lại kết quả gì. Nhập mô tả, chọn vị trí, đính ảnh, bấm Bắt đầu hay Tạm dừng không qua được ba câu này nên chuyển về đặc tả và sơ đồ hoạt động.

| Trước | Nay | Lý do |
|---|---|---|
| UC01 Đăng nhập | Bỏ khỏi hình, thành tiền điều kiện trong đặc tả | Đăng nhập là điều kiện để làm việc khác, không phải mục tiêu |
| UC06 Xác nhận kết quả xử lý, UC07 Báo sự cố chưa khắc phục | UC06 Nghiệm thu kết quả xử lý | Cùng một mục tiêu với hai kết cục: đóng hoặc trả lại thợ |
| UC11 Phân công xử lý sự cố | UC11 Điều phối xử lý sự cố | Gồm cả tiếp nhận, phân loại lại, giao lại, từ chối, gộp sự cố, cấu hình thợ |
| UC12 Xem báo cáo sự cố | UC12 Đánh giá hiệu quả xử lý sự cố | "Xem" là thao tác, đánh giá là mục tiêu |
| UC13 Quản lý người dùng và phân quyền | UC13 Quản lý tài khoản, quyền | Tránh nhầm với tác nhân Người dùng (cư dân) |
| UC14 Xem nhật ký hệ thống | UC14 Truy vết thay đổi dữ liệu | Như UC12 |
| UC15 Xem việc được giao | Bước 1 của UC16 | Kỹ thuật viên xem việc để xử lý, không dừng ở đó |
| UC21 Xem báo cáo tài chính | UC21 Theo dõi thu phí và công nợ | Như UC12 |
| (nằm trong UC20) | UC23 Hoàn tiền | Mục tiêu và quyền riêng (`payments.refund`) |
| (chưa có) | UC24 Quản lý bảng giá dịch vụ | Chương trình đã có, sơ đồ thiếu |
| (chưa có) | UC25 Phòng ngừa sự cố lặp lại, UC26 Kiểm định phân loại AI | Chức năng tuần 11 |

Mã của các use case còn lại giữ nguyên nên UC01, UC07, UC15 để trống, không cấp lại. UC09 rút gọn tên thành "Quản lý khu, toà, căn hộ".

**Quan hệ giữa các use case**

- Không còn include. Include chỉ dùng khi nhiều use case bắt buộc chạy chung một hành vi; các include cũ (nhập mô tả, xem việc được giao) là các bước của một use case duy nhất.
- Còn một extend: UC22 mở rộng UC03. Điểm mở rộng là sau khi phân loại, điều kiện là mô tả chưa đủ rõ.
- Quản trị viên kế thừa Quản lý BQL, đúng với bảng quyền: quản lý có mọi quyền trừ `users.manage` và `roles.manage`.
- Phân loại, tự giao thợ, gửi thư là bước của hệ thống trong UC03, UC11, UC16, không vẽ thành use case.

## 2. Bảng truy vết

Cột ca thử ghi tên phương thức trong `t.Tests`; mã `TT-…` là ca thử trên trình duyệt trong `docs/kiem-thu/HoSo_KiemThu.xlsx`. Ca thử nêu ở đây là ca có trong mã, kết quả từng lần chạy thuộc hồ sơ kiểm thử ở bước 7.

### 2.1. Người dùng

| Use case | Mục tiêu | Quy tắc | Controller, dịch vụ | Ca thử |
|---|---|---|---|---|
| UC02 Kích hoạt tài khoản | Có tài khoản gắn đúng căn đang ở | BR-CD-02 | `HomeController`: `Invite`, `Register`; `ResidentInvites` | `AddResidentWithoutAccount_SendsInvite_RegisteringThroughInviteLinksApartment`, `RegisteringWithResidentEmailButNoInvite_DoesNotLinkApartment` |
| UC03 Báo sự cố | Sự cố được ghi nhận và chuyển đến đúng người | BR-SC-01, 02, 07–12 | `Tenant/MaintenanceController`: `Create`, `TriageStatus`; `HazardRules`, `MaintenanceTriageWorker`, `MaintenanceDispatcher` | `Resident_Reports_SystemAssignsPlumber_PlumberResolves_ResidentConfirmsWithRating`, `Resident_ReportsCommonArea_OfOwnBuilding`, `UrgentGasReport_ShowsSafetyAdvice_AndStaysWithManagers`, `InvalidModelResponseKeepsPriorityAndDispatches` |
| UC22 Bổ sung thông tin sự cố | Yêu cầu mơ hồ được làm rõ để giao thợ | BR-SC-11 | `Tenant/MaintenanceController`: `AddInfo` | `Resident_AnswersFollowUpQuestion_ThenRequestIsDispatched` |
| UC04 Theo dõi sự cố | Biết sự cố đang ở bước nào, ai xử lý | BR-SC-13 | `Tenant/MaintenanceController`: `Index`, `Details` | `DoubleSubmit_OpensExistingRequest_AndTriageStatusAnswersOwnerOnly`, TT-46-10 |
| UC05 Huỷ yêu cầu sự cố | Rút yêu cầu khi không còn cần | BR-SC-03 | `Tenant/MaintenanceController`: `ChangeStatus`; `MaintenanceWorkflow` | `Resident_CannotCancelOnceWorkHasStarted`, `Resident_CancelsOnlyBeforeWorkStarts`, TT-46-08 |
| UC06 Nghiệm thu kết quả xử lý | Xác nhận đã sửa xong, hoặc trả lại để sửa tiếp | BR-SC-03, 06, 14, 15 | `Tenant/MaintenanceController`: `ChangeStatus`; `MaintenanceWorkflow`, `MaintenanceOverdueAlertService` | `Resident_ConfirmsOrReopensResolvedJob`, `UnconfirmedRequest_IsClosedBySystemAfterThreeDays`, TT-46-07 |
| UC19 Thanh toán hoá đơn | Trả đủ phí và được ghi nhận | BR-TP-03 | `Tenant/InvoicesController`: `Index`, `Details`, `Qr`, `Pdf`, `SubmitPayment`; `VietQrService` | `TwoRequests_SubmitPending_ReserveAtMostBalance`, `TenantInvoice_HasLocalVietQr_OnPageAndInPdf`, TT-44-09 |

### 2.2. Kỹ thuật viên

| Use case | Mục tiêu | Quy tắc | Controller, dịch vụ | Ca thử |
|---|---|---|---|---|
| UC16 Xử lý sự cố được giao | Sửa xong việc của mình và có kết quả lưu lại | BR-SC-03–07, 13, 15 | `JobsController`: `Index`, `Details`, `ChangeStatus`, `Resolve`; `MaintenanceWorkflow` | `Technician_CannotTouchJobAssignedToSomeoneElse`, `Resolve_RequiresResolutionNote`, `OnHoldTime_IsAddedToDueDate_WhenWorkResumes`, `Safety_NoEmergencyPause`, TT-46-05, TT-46-06 |

### 2.3. Quản lý BQL

| Use case | Mục tiêu | Quy tắc | Controller, dịch vụ | Ca thử |
|---|---|---|---|---|
| UC11 Điều phối xử lý sự cố | Mỗi sự cố có đúng người xử lý, đúng mức ưu tiên | BR-SC-03, 05, 06, 09, 12 | `Admin/MaintenanceController`: `Create`, `Assign`, `Reclassify`, `ChangeStatus`, `Resolve`, `LinkIncident`, `UnlinkIncident`, `DispatchSettings`, `SaveDispatchProfile`; `MaintenanceDispatchScoring`, `MaintenanceIncidentMatching` | `Admin_can_review_decisions_configure_dispatch_and_confirm_related_incidents`, `Safety_NoUnverifiedDowngrade`, `Dispatch_filters_unavailable_off_shift_and_capacity`, `L8_LockedTechnician_IsNotAutoAssigned`, TT-46-03, TT-46-09 |
| UC08 Thu phí sửa chữa | Chi phí sửa chữa được thu một lần, đúng yêu cầu | BR-SC-14 | `Admin/MaintenanceController`: `Charge`, `Resolve` | `Manager_CanChargeRepair_AfterTechnicianResolved_OnlyOnce`, `RepairInvoice_IsLinkedToRequest_AndNotChargedTwice` |
| UC12 Đánh giá hiệu quả xử lý sự cố | Biết việc xử lý có đạt SLA và hài lòng không | Bảng KPI 1.10 | `ReportsController`: `Maintenance`; `MaintenanceKpi` | `OnTimeRate_CountsOnlyResolvedRequests`, `ResponseOnTime_ComparesAcknowledgeWithResponseSla`, `Csat_AndTechnicianBreakdown`, `Safety_HoldBoundary_AgreesWithKpiAndPostgres` |
| UC25 Phòng ngừa sự cố lặp lại | Vùng hay hỏng được kiểm tra trước khi hỏng tiếp | Chỉ lên lịch cho vùng đang có cảnh báo, trong 90 ngày, không trùng lịch đang mở; hoàn thành phải ghi kết quả | `IntelligenceController`: `Prevent`, `Schedule`, `Complete`; `Prevention` | `Insights_admin_reviews_exports_revokes_and_schedules_with_duplicate_protection`, `Signals_deduplicate_confirmed_groups_and_respect_floor_and_time_boundaries` |
| UC26 Kiểm định phân loại AI | Biết AI phân loại có tin được không, chọn mẫu đúng | Chỉ duyệt và xuất mẫu; không tự huấn luyện, không đổi yêu cầu | `IntelligenceController`: `Index`, `Trial`, `Samples`, `Review`, `SaveReview`, `Export`; `Feedback`, `Benchmark` | `Export_requires_consent_and_does_not_include_account_or_ticket`, `Saved_runs_have_consistent_denominators_and_confusion_counts` |
| UC10 Quản lý cư trú | Biết đúng ai đang ở, ai đại diện từng căn | BR-CD-01, 02 | `ApartmentsController`: `AddResident`, `MoveOut`, `SetPrimary`, `ResendInvite`; `ResidentsController`: `Index` | `AddResident_MarksOccupied_AndMoveOutOfLastResident_MarksVacant`, `HeadLeaves_NextThenLastLeaves_HistoryPreserved`, `SqlCannotLeaveOnlyOrdinaryResidents` |
| UC09 Quản lý khu, toà, căn hộ | Danh mục căn đúng với toà nhà thật | BR-CH-01, 02 | `ProjectsController`: `Create`; `BuildingsController`: `Create`, `Edit`; `ApartmentsController`: `Create`, `Edit`, `Restore` | `CreateBuilding_GeneratesFloorsAndUnitCodes`, `DeletedCode_IsReservedUntilExplicitRestore_AndRestoresOriginalHistory` |
| UC24 Quản lý bảng giá dịch vụ | Đơn giá dùng cho hoá đơn kỳ tới là đúng | BR-TP-01 | `Admin/UtilitiesController`: `Types`, `CreateType`, `EditType`, `DeleteType` | `L6_DeletingServiceType_KeepsOldInvoiceLines` |
| UC17 Ghi chỉ số điện nước | Có chỉ số đúng để tính tiền kỳ | BR-TP-02 | `Admin/UtilitiesController`: `Index`, `EditReading`, `Bulk`, `DeleteReading` | `BulkReadings_SavesConsumption_AndSkipsDecreasingMeter`, `Reading_RejectedForInvoicedPeriod_AndInvalidMonth`, TT-44-13 |
| UC18 Lập hoá đơn | Mỗi căn có hoá đơn đúng, không trùng kỳ | BR-TP-01, 04, 06, 07 | `ApartmentsController`: `GenerateInvoice`; `BuildingsController`: `GenerateInvoices`; `Admin/InvoicesController`: `CreateOneOff`, `EditItems`, `Cancel`; `InvoiceGenerator`, `InvoiceGenerationService` | `MonthlyInvoice_ChargesAreaTimesRate_PlusReadingsAndFixedCharges_Once`, `LateFee_UsesUnpaidBalance_OnlyOnce`, `CancelledInvoice_NoCollectibleDebt_NoPendingPayment`, `TwoManagers_SameMonthlyInvoice_OnlyOneIssued`, `LateFee_PaymentApprovedMeanwhile_EveryInvoiceStillCharged` |
| UC20 Đối soát thanh toán | Số đã thu khớp số tiền thật nhận | BR-TP-03, 07 | `Admin/InvoicesController`: `PendingPayments`, `ApprovePayment`, `RejectPayment`, `RecordPayment` | `TwoManagers_SamePending_ExactlyOnce`, `ApproveVsReject_ResultMatchesWinningDecision`, `DirectPayments_TwoManagers_OneReceipt_OneAudit` |
| UC23 Hoàn tiền | Trả lại khoản đã thu, công nợ trở về đúng | BR-TP-05 | `PaymentsController`: `Index`, `Refund` | `Refund_CanContinueAfterPartialRefund`, `TwoManagers_ConcurrentPartialRefunds_OnlyOneCommits`, `L5_FullyRefundedInvoice_IsNotADeadEnd` |
| UC21 Theo dõi thu phí và công nợ | Biết còn ai nợ, nợ bao lâu | Bảng KPI 1.10 | `ReportsController`: `Finance`, `Arrears`, `Occupancy`; `Admin/DashboardController`: `Index` | `AdminPages_Render` chỉ kiểm trang mở được; số liệu dựa vào đối chiếu SQL ở Chương 4 |
| UC14 Truy vết thay đổi dữ liệu | Biết ai đổi gì, lúc nào | BR-SC-13; quyền `audit.view` | `AuditLogsController`: `Index`, `Details` | `AuditLog_RecordsGeneratedKeyOfNewRow`, `AuditLog_DoesNotStorePasswordHash` |

### 2.4. Quản trị viên

| Use case | Mục tiêu | Quy tắc | Controller, dịch vụ | Ca thử |
|---|---|---|---|---|
| UC13 Quản lý tài khoản, quyền | Mỗi người chỉ làm được việc của vai trò mình | BR-PQ-01 | `UsersController`: `Index`, `Edit`, `ToggleLock`; `RolesController`: `Index`, `Save`; `PermissionService` | `Manager_CanListUsers_ButCannotEditUsersRolesOrPromoteSelf`, `Admin_CannotLockOwnAccount`, `L7_UsersFilteredByRole_ShowsMatchingUsersOnFirstPage` |

Đăng nhập, quên mật khẩu, đăng xuất (`HomeController`: `Login`, `ForgotPassword`, `ResetPassword`, `Logout`) là tiền điều kiện chung, có ca `Login_LocksAccountAfterFiveFailures` và `ForgotPassword_EmailsResetLink`.

## 3. Đặc tả thay cho Bảng 3.1 và 3.2

### UC03 – Báo sự cố

| Mục | Nội dung |
|---|---|
| Tác nhân | Người dùng; tác nhân phụ: Mô hình AI, Dịch vụ email |
| Mục tiêu | Sự cố được ghi nhận và chuyển đến đúng người xử lý |
| Tiền điều kiện | Người dùng đã đăng nhập và đang cư trú tại căn (BR-SC-01). |
| Hậu điều kiện | Có một yêu cầu ở trạng thái Mới gửi hoặc Đã tiếp nhận, có hạn xử lý và dòng lịch sử đầu tiên. |
| Luồng chính | 1. Người dùng mô tả sự cố, cho biết xảy ra trong căn hay ở khu vực chung; có thể chọn loại, mức ưu tiên và đính kèm ảnh.<br>2. Hệ thống kiểm tra dấu hiệu nguy hiểm, cấp số yêu cầu, tính hạn xử lý và lưu.<br>3. Người dùng thấy ngay yêu cầu vừa gửi.<br>4. Hệ thống nhờ Mô hình AI phân loại ở nền rồi gộp với lựa chọn của người dùng (BR-SC-09).<br>5. Hệ thống giao cho thợ đúng chuyên môn, đang nhận việc và có điểm điều phối cao nhất, rồi gửi thư giao việc (BR-SC-12). |
| Điểm mở rộng | Sau bước 4, nếu mô tả chưa đủ rõ: UC22 Bổ sung thông tin sự cố. |
| Luồng thay thế | Ở bước 4, nếu yêu cầu đã là Khẩn cấp hoặc có dấu hiệu nguy hiểm: không chờ AI, chuyển thẳng sang bước 5.<br>Ở bước 4, nếu AI lỗi hoặc quá thời gian chờ: giữ lựa chọn của người dùng, báo quản trị viên (BR-SC-10).<br>Ở bước 5, nếu mô tả mơ hồ: không giao thợ; người dùng và quản lý nhận câu hỏi. Người dùng trả lời thì yêu cầu được phân loại lại.<br>Ở bước 5, nếu rò gas hoặc có người mắc kẹt: không giao thợ, quản lý nhận thư để điều người.<br>Ở bước 5, nếu không có thợ phù hợp: quản lý nhận thư "Cần phân công".<br>Ở bước 5, nếu mức Khẩn cấp: quản lý nhận thêm thư "Cần theo dõi". |
| Ngoại lệ | Chưa cư trú ở căn nào: không cho tạo.<br>Khu vực chung không ghi vị trí: báo lỗi tại ô Vị trí.<br>Gửi lại cùng nội dung trong 2 phút: mở yêu cầu đã có, không tạo thêm.<br>Gửi thư lỗi: ghi lại lỗi, yêu cầu đã lưu không bị ảnh hưởng. |

### UC16 – Xử lý sự cố được giao

| Mục | Nội dung |
|---|---|
| Tác nhân | Kỹ thuật viên; tác nhân phụ: Dịch vụ email |
| Mục tiêu | Sự cố được sửa xong và có kết quả lưu lại để người dùng nghiệm thu |
| Tiền điều kiện | Kỹ thuật viên đã đăng nhập; yêu cầu được giao cho chính họ (BR-SC-04). |
| Hậu điều kiện | Yêu cầu ở trạng thái Đã xử lý, có kết quả và dòng lịch sử; người báo nhận thư. |
| Luồng chính | 1. Kỹ thuật viên xem các việc được giao và chọn một yêu cầu.<br>2. Đến nơi, kỹ thuật viên bắt đầu xử lý; yêu cầu chuyển Đang xử lý.<br>3. Sửa xong, kỹ thuật viên ghi nguyên nhân, cách xử lý, có thể kèm ảnh nghiệm thu.<br>4. Hệ thống lưu kết quả, chuyển yêu cầu sang Đã xử lý và gửi thư cho người báo. |
| Luồng thay thế | Giữa bước 2 và 3, nếu phải chờ vật tư hoặc hẹn lịch: kỹ thuật viên tạm dừng kèm lý do; khi tiếp tục, hạn dời đúng thời gian đã dừng (BR-SC-07). Yêu cầu Khẩn cấp không được tạm dừng.<br>Khi đang tạm dừng mà quản lý nâng lên Khẩn cấp: yêu cầu tự trở lại Đang xử lý.<br>Sau bước 4, nếu người dùng báo chưa khắc phục (UC06): yêu cầu trở lại Đang xử lý. |
| Ngoại lệ | Mở việc của người khác: trả về không tìm thấy.<br>Hoàn tất mà chưa ghi kết quả: bị chặn (BR-SC-06).<br>Gửi thư lỗi: ghi lại lỗi, kết quả đã lưu không bị ảnh hưởng. |

## 4. Khác biệt đã xử lý

| Sơ đồ (hình trong Word) | Sai lệch so với chương trình | Đã sửa |
|---|---|---|
| Use case tổng quát (3.1) | Có đăng nhập, ô "Xem…", thiếu hoàn tiền, bảng giá, tuần 11; nhật ký chỉ nối Quản trị viên trong khi quản lý có `audit.view` | 23 use case theo mục tiêu; UC14 nối Quản lý BQL |
| Use case chi tiết (3.2, 3.3) | Tách thao tác nhập liệu, đính ảnh thành include/extend | Một hình phân hệ sự cố, một extend có ghi điều kiện |
| Trạng thái (1.3) | Thiếu điều kiện nâng khẩn cấp, tạm dừng | Khớp 11 chuyển trạng thái trong `MaintenanceWorkflow` và trigger trong CSDL |
| BPMN TO-BE (1.2) | Phân loại trước khi lưu; nhãn đè đường, nhánh khó dò | Lưu trước, phân loại sau; một pool nhiều làn, hệ thống là một làn; mọi nhánh có điều kiện và điểm kết thúc |
| BPMN thu phí (1.4), AS-IS (1.1) | Bố cục nhỏ, đường đi khó theo | Bố cục lại, giữ nghĩa |
| Ngữ cảnh (1.5) | Nhật ký đi tới Quản trị viên; thiếu bảng giá, quyền | Luồng thẳng theo từng tác nhân, nhật ký tới Quản lý BQL |
| ERD (2.1), lược đồ (2.2), lớp (3.4) | 20 bảng, thiếu năm bảng tuần 11; chưa thể hiện người đại diện và giới hạn tổng đã thu | 25 bảng lấy từ CSDL tạm chạy đủ migration; `LaDaiDien` trên mối kết hợp cư trú; ba ghi chú ràng buộc |
| Hoạt động tiếp nhận (3.8), tuần tự báo sự cố (3.5) | Gọi AI cả khi khẩn cấp | Yêu cầu khẩn cấp hoặc nguy hiểm bỏ qua AI |
| Hoạt động điều phối (3.9) | Giao người ít việc nhất | Lọc thợ không sẵn sàng, ngoài ca, đủ tải rồi chọn điểm cao nhất |
| Triển khai (3.10) | Thiếu tác vụ nền phân loại; ghi "cư dân" khác các hình còn lại | Bổ sung và thống nhất tên |

Các điểm nghiệp vụ được thể hiện như sau:

- **Cư trú theo thời gian**: `NgayVaoO`, `NgayChuyenDi` nằm trên mối kết hợp cư trú. Căn đang có người ở có đúng một người đại diện, trigger kiểm tra lúc kết thúc giao dịch.
- **Thanh toán, hoàn tiền**: tổng đã thu không vượt tổng tiền hoá đơn (trigger `trg_kiem_tra_tong_thanh_toan`). Hoàn tiền là thay đổi trên chính khoản thu, không có bảng riêng.
- **Huỷ, lập lại hoá đơn**: mỗi căn mỗi kỳ một hoá đơn tháng *chưa huỷ*, nên huỷ xong lập lại được. Ràng buộc này là UNIQUE có điều kiện nên ghi ở bảng quy tắc, không ghi được bằng bản số trên ERD.
- **Quyền ưu tiên**: người dùng chỉ đề xuất mức lúc báo; luật và AI chỉ nâng; chỉ BQL được hạ, phải xác minh và ghi lý do.

## 5. Khác biệt còn lại, có giải thích

1. **Tên cột tiếng Anh: đã xử lý.** Năm bảng tuần 11 đã đổi cột sang tiếng Việt bằng migration `20261222142928_Tuan11TenCotTiengViet`; bảng tên cũ, tên mới ở mục 8.
2. **Cột người thao tác không có khoá ngoại.** `NhatKyQuyetDinhBaoTri.NguoiThucHien`, `NhomSuCoBaoTri.NguoiTao`, `DuyetMauBaoTri.NguoiDuyet`, `LichKiemTraBaoTri.NguoiTao` và `NguoiHoanThanh` chỉ lưu vết, không nối tới `NguoiDung`, nên tên không có đuôi `Id` và ERD không vẽ quan hệ.
3. **Kiểm quyền không đồng đều.** Báo cáo, bảng điều khiển và chỉ số, bảng giá chỉ kiểm vai trò Quản trị/Quản lý, chưa kiểm mã quyền như các phân hệ khác. Với hai vai trò hiện có thì kết quả không đổi, nhưng thu hồi quyền của Quản lý sẽ không chặn được ba trang này.
4. **CSDL chính** còn ở lược đồ tuần 10; sơ đồ thể hiện lược đồ của mã hiện tại.
5. **Cỡ chữ khi in.** Hình 2.2 và 3.4 có thêm năm bảng nên chữ nhỏ nhất còn khoảng 5,1–5,2 pt, thấp nhất là hình 3.7 (5,0 pt). Ở bước 8 nên đặt các hình này trên trang ngang và xem bản in thử.
6. **UC21** chưa có ca tự động kiểm số liệu, bổ sung hoặc ghi rõ ở bước 7.

## 6. AS-IS: phần có nguồn và phần giả định

| Nội dung | Căn cứ | Mức tin cậy |
|---|---|---|
| Kênh báo, ghi sổ, gọi thợ, báo kết quả (P1–P6) | Quan sát, phỏng vấn trực tiếp cư dân và lễ tân một chung cư | Không ghi âm, không có biên bản, nên người ngoài nhóm không kiểm chứng được |
| Trường thông tin của phiếu sửa chữa | Mẫu đơn Pruksa và mẫu phổ biến ở Phụ lục 4 | Tài liệu tham khảo, không phải của đơn vị khảo sát |
| Tính phí, thu tiền, công nợ (P7, P8) | Không có khảo sát | Giả định |
| Ngưỡng SLA, quy mô toà nhà | Nhóm đặt | Giả định |

Câu đề nghị thêm vào mục 1.2.6: "Khảo sát mới thực hiện ở một chung cư và không có biên bản, nên quy trình hiện tại là mô tả theo ghi nhận của nhóm, chưa được đơn vị xác nhận bằng văn bản. Phần thu phí là giả định."

Nếu xin được, một biên bản ngắn có chữ ký của người được phỏng vấn, hoặc một ảnh sổ tiếp nhận đã che thông tin cá nhân, sẽ khép được điểm này.

## 7. Chữ cần sửa trong Word ở bước 8

| Vị trí | Sửa thành |
|---|---|
| 1.1.1 dòng 6, Bảng 1.6 dòng Giao việc, FR-06, US04, BR-SC-12 | Bỏ "ít việc nhất"; ghi giao cho thợ đúng chuyên môn, đang nhận việc, có điểm điều phối cao nhất (đúng toà, tải việc, việc gần quá hạn) |
| 1.2.6, nhận định P3 | Thêm ca làm và số việc tối đa của thợ |
| 1.3.1, đoạn dẫn Hình 1.2 | Bỏ câu hai pool và nét đứt; ghi mỗi làn là một bên, hệ thống là một làn |
| Bảng 1.7 | Đang xử lý → Tạm dừng: trừ mức Khẩn cấp. Tạm dừng → Đang xử lý: thêm trường hợp nâng lên Khẩn cấp. Mới gửi → Đã tiếp nhận: quản lý có thể tiếp nhận mà chưa giao thợ |
| BR-SC-09 | Thêm: chỉ BQL được hạ mức, phải xác minh và ghi lý do |
| BR-SC-10 | Thêm: yêu cầu Khẩn cấp hoặc nguy hiểm không chờ AI |
| BR-CH-01 | Thêm: mã của căn đã xoá vẫn được giữ, chỉ khôi phục lại căn đó |
| BR-CD-01 | "Căn đang có người ở có đúng một người đại diện"; cơ chế thêm trigger |
| FR-01 | UC13; đăng nhập là tiền điều kiện chung |
| FR-07, FR-11 | Giữ UC11, thêm gộp sự cố và cấu hình thợ |
| FR-08, US03 | UC16 |
| FR-10 | UC04–UC06, UC22 |
| FR-12 | Tác nhân: Quản lý, Quản trị |
| FR-13 | Thêm UC24 |
| FR-15 | UC18, UC23 |
| Bảng 1.11 | Thêm FR cho UC25, UC26 (Could) |
| US02 | UC04, UC06 |
| Mục 2.1, kết chương 2, Bảng 2.1 | 20 bảng → 25 bảng; 15 thực thể → 20 thực thể |
| 2.4, câu "cả 20 quan hệ" đạt BCNF | 25 quan hệ, thêm năm quan hệ ở mục 8; 24 quan hệ đạt BCNF, riêng `NhatKyQuyetDinhBaoTri` đạt 2NF (sửa 23/12/2026) |
| Phụ lục 3 | Thêm từ điển dữ liệu, bản số và phụ thuộc hàm của năm bảng tuần 11 |
| 2.5, dòng "ba trigger" | Năm trigger: ba trigger cũ (chuyển trạng thái, khoá chỉ số đã xuất, tổng thanh toán) và `CT_CanHo_CuTru`, `CT_CuTru_DaiDien` cho người đại diện |
| 3.1.1 | Viết lại đoạn dẫn: bỏ UC01, UC15; nêu đăng nhập là tiền điều kiện của mọi use case trừ UC02 |
| 3.1.2, Hình 3.2, 3.3 | Còn một hình; các hình sau trong chương lùi một số |
| Bảng 3.1, 3.2 | Thay bằng mục 3 ở trên |

Câu gợi ý cho 3.1.1: "Mỗi use case ở Hình 3.1 là một mục tiêu mà tác nhân đạt được sau khi làm việc với hệ thống. Trừ kích hoạt tài khoản, mọi use case đều yêu cầu đăng nhập nên đăng nhập được ghi ở tiền điều kiện, không vẽ thành use case. Các bước nhập liệu và chuyển trạng thái nằm trong đặc tả và sơ đồ hoạt động."

## 8. Năm bảng tuần 11: tên cột và phụ thuộc hàm

Chỉ đổi tên cột, chỉ mục và ràng buộc trong CSDL; mã C# giữ tên thuộc tính cũ và ánh xạ trong `AppDbContext`.

| Bảng | Tên cũ → tên mới |
|---|---|
| `CauHinhDieuPhoiTho` | `UserId` → `NguoiDungId`, `Available` → `SanSang`, `BuildingId` → `ToaNhaId`, `StartMinute` → `PhutVaoCa`, `EndMinute` → `PhutHetCa`, `MaxActive` → `SoViecToiDa` |
| `NhomSuCoBaoTri` | `Id` → `NhomSuCoBaoTriId`, `CreatedAt` → `NgayTao`, `CreatedById` → `NguoiTao`, `Revision` → `PhienBan` |
| `NhatKyQuyetDinhBaoTri` | `Id` → `NhatKyQuyetDinhBaoTriId`, `MaintenanceRequestId` → `YeuCauBaoTriId`, `Kind` → `LoaiQuyetDinh`, `CreatedAt` → `ThoiDiem`, `ActorId` → `NguoiThucHien`, `BeforeCategory` → `LoaiSuCoTruoc`, `BeforePriority` → `MucUuTienTruoc`, `ModelCategory` → `LoaiSuCoAi`, `ModelPriority` → `MucUuTienAi`, `FinalCategory` → `LoaiSuCoSau`, `FinalPriority` → `MucUuTienSau`, `ModelName` → `TenMoHinh`, `RawModelJson` → `KetQuaMoHinh`, `LatencyMs` → `ThoiGianPhanLoaiMs`, `Detail` → `NoiDung` |
| `DuyetMauBaoTri` | `Id` → `DuyetMauBaoTriId`, `DecisionId` → `NhatKyQuyetDinhBaoTriId`, `Approved` → `DaDuyet`, `Reviewer` → `NguoiDuyet`, `ReviewedAt` → `NgayDuyet`, `TrainingText` → `NoiDungMau`, `TrainingSummary` → `TomTatMau`, `Category` → `LoaiSuCo`, `Priority` → `MucUuTien`, `Dangerous` → `CoNguyHiem`, `Handler` → `NhomXuLy`, `Question` → `CauHoiLai` |
| `LichKiemTraBaoTri` | `Id` → `LichKiemTraBaoTriId`, `BuildingId` → `ToaNhaId`, `Floor` → `SoTang`, `Category` → `LoaiSuCo`, `Scheduled` → `NgayKiemTra`, `CreatedBy` → `NguoiTao`, `CreatedAt` → `NgayTao`, `CompletedBy` → `NguoiHoanThanh`, `CompletedAt` → `NgayHoanThanh`, `Result` → `KetQua` |

Khoá ứng viên và phụ thuộc hàm, dùng cho Phụ lục 3:

| Quan hệ | Khoá ứng viên | Ghi chú |
|---|---|---|
| `CauHinhDieuPhoiTho` | `NguoiDungId` | Khoá chính đồng thời là khoá ngoại, mỗi thợ nhiều nhất một cấu hình |
| `NhomSuCoBaoTri` | `NhomSuCoBaoTriId` | Yêu cầu trỏ về nhóm qua `YeuCauBaoTri.NhomSuCoId` |
| `NhatKyQuyetDinhBaoTri` | `NhatKyQuyetDinhBaoTriId` | Loại và mức trước, AI, sau là giá trị tại thời điểm quyết định, không phải bản sao dư thừa của yêu cầu |
| `DuyetMauBaoTri` | `DuyetMauBaoTriId`; `NhatKyQuyetDinhBaoTriId` | Mỗi quyết định được duyệt nhiều nhất một lần. Nhãn do người duyệt chọn, không suy ra được từ quyết định gốc |
| `LichKiemTraBaoTri` | `LichKiemTraBaoTriId` | (`ToaNhaId`, `SoTang`, `LoaiSuCo`) chỉ duy nhất khi lịch chưa hoàn thành, nên là ràng buộc, không phải phụ thuộc hàm |

Ở cả năm quan hệ, mỗi khoá ứng viên xác định mọi thuộc tính còn lại. Bốn quan hệ không có phụ thuộc hàm nào khác nên đạt BCNF. Riêng `NhatKyQuyetDinhBaoTri` có thêm `KetQuaMoHinh → LoaiSuCoAi, MucUuTienAi`, vế trái không phải khoá, nên chỉ đạt 2NF (sửa 23/12/2026). Nhóm giữ cả ba cột: kết quả gốc để truy vết, hai cột kia để lọc và thống kê.

## 9. Đối chiếu với nhận xét của thầy về mô hình

| Thầy nhận xét (tóm ý) | Kết quả | Trạng thái |
|---|---|---|
| Use case đang mô tả thao tác giao diện; chỉ giữ use case thật | Mục 1: 23 use case theo mục tiêu, mỗi ô có quy tắc, mã nguồn và ca thử ở mục 2 | Xong trên sơ đồ |
| Kiểm tra include, extend | Không còn include; một extend (UC22) có điều kiện | Xong trên sơ đồ |
| Đưa nhập liệu sang activity diagram | Nhập mô tả, vị trí, ảnh nằm ở sơ đồ hoạt động và đặc tả | Xong trên sơ đồ |
| Sơ đồ thống nhất với quy tắc và chương trình | Mục 4; tên bảng, cột lấy từ CSDL tạm chạy đủ migration | Xong trên sơ đồ, chữ trong Word chưa sửa (mục 7) |
| BPMN nhỏ, kiểm tra đường đi | Ba BPMN bố cục lại, mọi nhánh có điều kiện và điểm kết thúc | Xong, cần xem bản in |
| Kiểm tra chuyển trạng thái | Khớp 11 chuyển trạng thái trong chương trình và trigger | Xong |
| ERD: quan hệ có điều kiện, cư trú theo thời gian, thanh toán, ràng buộc liên bảng | Thuộc tính trên mối kết hợp cư trú, ba ghi chú ràng buộc, 25 bảng | Xong; điều kiện UNIQUE một phần ghi ở bảng quy tắc |
| Khảo sát AS-IS chưa đủ minh chứng độc lập | Mục 6 tách nguồn và giả định | **Chưa khép được**, cần biên bản hoặc ảnh sổ từ đơn vị khảo sát |
| Kết luận nói CSDL bảo đảm toàn bộ quy tắc | Phân biệt quy tắc do CSDL giữ và do ứng dụng giữ (cột cơ chế, mục 2.5) | Rà câu kết luận ở bước 8 |
